
from typing import Any

from app.schemas.canvas import CanvasDocument
from app.schemas.design import SuggestionResponse


class LayoutValidator:
    """
    Validates and normalizes AI-generated canvas layouts.

    Responsibilities:
    - Preserve original element IDs and content.
    - Restrict newly generated elements.
    - Normalize element geometry.
    - Prevent text element overlaps.
    - Keep decorative shapes behind original elements.
    """

    MAX_DECORATIVE_ELEMENTS = 2
    DECORATIVE_ID_PREFIX = "ai-deco-"
    MIN_ELEMENT_SIZE = 1.0
    OVERLAP_TOLERANCE = 2.0

    def validate(
        self,
        original_canvas: CanvasDocument,
        response: SuggestionResponse,
    ) -> SuggestionResponse:
        """
        Validate all suggestions against the original canvas.
        Returns a normalized SuggestionResponse.
        """

        original_elements = self._flatten_elements(
            original_canvas.elements
        )

        original_by_id = {
            element.id: element
            for element in original_elements
        }

        validated_suggestions = []

        for suggestion in response.suggestions:
            generated_elements = self._flatten_elements(
                suggestion.elements
            )

            self._validate_unique_ids(generated_elements)

            generated_by_id = {
                element.id: element
                for element in generated_elements
            }

            # Every original element must be preserved.
            missing_ids = (
                set(original_by_id) - set(generated_by_id)
            )

            if missing_ids:
                raise ValueError(
                    f"Suggestion '{suggestion.id}' removed "
                    f"original elements: {sorted(missing_ids)}"
                )

            # Identify newly generated elements.
            new_elements = [
                element
                for element in generated_elements
                if element.id not in original_by_id
            ]

            self._validate_new_elements(new_elements)

            # Verify original elements retain their identity
            # and important content.
            for element_id, original in original_by_id.items():
                generated = generated_by_id[element_id]

                self._validate_original_element(
                    original,
                    generated,
                )

            # Normalize all element geometry recursively.
            normalized_elements = [
                self._normalize_element(
                    element,
                    original_canvas.width,
                    original_canvas.height,
                )
                for element in suggestion.elements
            ]

            # Move new decorative shapes behind original content.
            decorative_elements = [
                element
                for element in normalized_elements
                if element.id.startswith(self.DECORATIVE_ID_PREFIX)
            ]

            original_and_other_elements = [
                element
                for element in normalized_elements
                if not element.id.startswith(
                    self.DECORATIVE_ID_PREFIX
                )
            ]

            normalized_elements = (
                decorative_elements + original_and_other_elements
            )

            # Check for overlapping visible text elements.
            self._validate_text_overlaps(normalized_elements)

            validated_suggestions.append(
                suggestion.model_copy(
                    update={"elements": normalized_elements}
                )
            )

        return response.model_copy(
            update={"suggestions": validated_suggestions}
        )

    def _flatten_elements(self, elements: list) -> list:
        """Return all elements, including nested group children."""

        flattened = []

        for element in elements:
            flattened.append(element)

            if element.type == "group":
                flattened.extend(
                    self._flatten_elements(element.children)
                )

        return flattened

    def _validate_unique_ids(self, elements: list) -> None:
        """Reject duplicate element IDs."""

        ids = [element.id for element in elements]

        if len(ids) != len(set(ids)):
            raise ValueError(
                "Generated layout contains duplicate element IDs."
            )

    def _validate_new_elements(self, new_elements: list) -> None:
        """Allow only a maximum of two decorative shapes."""

        if len(new_elements) > self.MAX_DECORATIVE_ELEMENTS:
            raise ValueError(
                "AI generated more than two new decorative elements."
            )

        for element in new_elements:
            if not element.id.startswith(self.DECORATIVE_ID_PREFIX):
                raise ValueError(
                    f"New element '{element.id}' must use "
                    f"the '{self.DECORATIVE_ID_PREFIX}' prefix."
                )

            if element.type not in {"rectangle", "circle"}:
                raise ValueError(
                    f"New decorative element '{element.id}' "
                    "must be a rectangle or circle."
                )

    def _validate_original_element(
        self,
        original: Any,
        generated: Any,
    ) -> None:
        """Ensure original element identity and content are preserved."""

        if original.type != generated.type:
            raise ValueError(
                f"Element '{original.id}' changed type from "
                f"'{original.type}' to '{generated.type}'."
            )

        if original.type == "text":
            if original.content != generated.content:
                raise ValueError(
                    f"Original text content was changed for "
                    f"element '{original.id}'."
                )

        if original.type == "image":
            if original.src != generated.src:
                raise ValueError(
                    f"Original image source was changed for "
                    f"element '{original.id}'."
                )

        if original.type == "icon":
            if original.iconName != generated.iconName:
                raise ValueError(
                    f"Original icon was changed for "
                    f"element '{original.id}'."
                )

    def _normalize_element(
        self,
        element: Any,
        canvas_width: float,
        canvas_height: float,
    ) -> Any:
        """
        Clamp element geometry to the canvas boundaries.
        Recursively normalize group children.
        """

        width = min(
            max(float(element.width), self.MIN_ELEMENT_SIZE),
            float(canvas_width),
        )

        height = min(
            max(float(element.height), self.MIN_ELEMENT_SIZE),
            float(canvas_height),
        )

        x = min(
            max(float(element.x), 0.0),
            float(canvas_width) - width,
        )

        y = min(
            max(float(element.y), 0.0),
            float(canvas_height) - height,
        )

        updates = {
            "x": x,
            "y": y,
            "width": width,
            "height": height,
        }

        if element.type == "group":
            updates["children"] = [
                self._normalize_element(
                    child,
                    canvas_width,
                    canvas_height,
                )
                for child in element.children
            ]

        return element.model_copy(update=updates)

    def _validate_text_overlaps(self, elements: list) -> None:
        """Reject overlapping visible text element bounding boxes."""

        all_elements = self._flatten_elements(elements)

        text_elements = [
            element
            for element in all_elements
            if element.type == "text"
            and element.visible
            and element.opacity > 0
        ]

        for index, first in enumerate(text_elements):
            for second in text_elements[index + 1:]:
                overlap_x = (
                    first.x < second.x + second.width
                    - self.OVERLAP_TOLERANCE
                    and first.x + first.width
                    > second.x + self.OVERLAP_TOLERANCE
                )

                overlap_y = (
                    first.y < second.y + second.height
                    - self.OVERLAP_TOLERANCE
                    and first.y + first.height
                    > second.y + self.OVERLAP_TOLERANCE
                )

                if overlap_x and overlap_y:
                    raise ValueError(
                        "Text elements overlap: "
                        f"'{first.id}' and '{second.id}'."
                    )