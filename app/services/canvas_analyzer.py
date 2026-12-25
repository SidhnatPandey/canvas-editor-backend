
from __future__ import annotations

import re
from typing import TypeAlias

from app.schemas.canvas import (
    CanvasDocument,
    CanvasElement,
    TextElement,
    ImageElement,
    GroupElement,
    RectangleElement,
    CircleElement,
    LineElement,
    IconElement,
)
from app.schemas.analysis import (
    AnalyzedElement,
    CanvasAnalysis,
    ElementRole,
)


ElementEntry: TypeAlias = tuple[CanvasElement, str | None]


class CanvasAnalyzer:
    """
    Deterministic analyzer for canvas elements.

    It identifies semantic roles without making AI API calls.
    """

    HEADLINE_WORDS = {
        "headline", "heading", "title", "main title",
        "hero title", "main heading",
    }

    SUBHEADLINE_WORDS = {
        "subtitle", "subheading", "sub headline",
        "description", "tagline", "sub title",
    }

    BODY_WORDS = {
        "body", "paragraph", "content", "details",
        "description text",
    }

    CONTAINER_WORDS = {
        "background", "container", "card", "panel",
        "frame", "section", "wrapper",
    }

    def analyze(self, canvas: CanvasDocument) -> CanvasAnalysis:
        entries = self._flatten_elements(canvas.elements)

        text_entries = [
            (element, parent_id)
            for element, parent_id in entries
            if isinstance(element, TextElement)
        ]

        image_entries = [
            (element, parent_id)
            for element, parent_id in entries
            if isinstance(element, ImageElement)
        ]

        text_roles = self._classify_text(text_entries, canvas)
        image_roles = self._classify_images(image_entries)

        analyzed_elements: list[AnalyzedElement] = []

        for element, parent_id in entries:
            if isinstance(element, TextElement):
                role, confidence, reason = text_roles[element.id]

            elif isinstance(element, ImageElement):
                role, confidence, reason = image_roles[element.id]

            elif isinstance(
                element,
                (RectangleElement, CircleElement, LineElement, IconElement),
            ):
                role, confidence, reason = self._classify_shape(
                    element,
                    canvas,
                )

            else:
                role = "unknown"
                confidence = 0.5
                reason = "Element type requires further analysis."

            analyzed_elements.append(
                AnalyzedElement(
                    element_id=element.id,
                    element_type=element.type,
                    role=role,
                    confidence=confidence,
                    reason=reason,
                    x=element.x,
                    y=element.y,
                    width=element.width,
                    height=element.height,
                    parent_id=parent_id,
                )
            )

        role_counts: dict[str, int] = {}
        for item in analyzed_elements:
            role_counts[item.role] = role_counts.get(item.role, 0) + 1

        text_hierarchy = [
            element.id
            for element, _ in sorted(
                text_entries,
                key=lambda item: item[0].fontSize,
                reverse=True,
            )
        ]

        has_headline = role_counts.get("headline", 0) > 0
        has_subheadline = role_counts.get("subheadline", 0) > 0
        has_hero_media = role_counts.get("hero_media", 0) > 0

        notes = []

        if not has_headline:
            notes.append("No clear headline was identified.")

        if not has_subheadline:
            notes.append("No clear subheadline was identified.")

        if not has_hero_media:
            notes.append("No hero image was identified.")

        if not text_entries:
            notes.append("The canvas contains no text elements.")

        return CanvasAnalysis(
            canvas_width=canvas.width,
            canvas_height=canvas.height,
            elements=analyzed_elements,
            text_hierarchy=text_hierarchy,
            element_counts=role_counts,
            has_headline=has_headline,
            has_subheadline=has_subheadline,
            has_hero_media=has_hero_media,
            notes=notes,
        )

    def _flatten_elements(
        self,
        elements: list[CanvasElement],
        parent_id: str | None = None,
    ) -> list[ElementEntry]:
        result: list[ElementEntry] = []

        for element in elements:
            result.append((element, parent_id))

            if isinstance(element, GroupElement):
                result.extend(
                    self._flatten_elements(
                        element.children,
                        parent_id=element.id,
                    )
                )

        return result

    
    def _classify_text(
        self,
        text_entries: list[ElementEntry],
        canvas: CanvasDocument,
    ) -> dict[str, tuple[ElementRole, float, str]]:
        results: dict[
            str,
            tuple[ElementRole, float, str]
        ] = {}

        if not text_entries:
            return results

        max_font_size = max(
            element.fontSize
            for element, _ in text_entries
        )

        # First identify roles using explicit element names.
        remaining = []

        headline_names = {
            "headline",
            "heading",
            "title",
            "main heading",
            "main title",
        }

        subheadline_names = {
            "subtitle",
            "subheadline",
            "sub heading",
            "sub title",
            "sub heading text",
        }

        body_names = {
            "body",
            "paragraph",
            "description",
            "content",
            "body text",
        }

        for element, _ in text_entries:
            name = (element.name or "").lower().replace("_", " ").strip()

            if name in headline_names:
                results[element.id] = (
                    "headline",
                    0.98,
                    "Identified from the element name.",
                )

            elif name in subheadline_names:
                results[element.id] = (
                    "subheadline",
                    0.95,
                    "Identified from the element name.",
                )

            elif name in body_names:
                results[element.id] = (
                    "body",
                    0.95,
                    "Identified from the element name.",
                )

            else:
                remaining.append(element)

        # If no headline was explicitly named, infer one.
        if not any(
            role == "headline"
            for role, _, _ in results.values()
        ):
            eligible = [
                element
                for element in remaining
                if len(element.content.split()) <= 15
                and len(element.content.strip()) > 0
            ]

            if eligible:
                headline = max(
                    eligible,
                    key=lambda element: (
                        element.fontSize,
                        -element.y,
                    ),
                )

                results[headline.id] = (
                    "headline",
                    0.80,
                    "Largest eligible text by font size.",
                )

        # Identify one likely subheadline from the remaining text.
        if not any(
            role == "subheadline"
            for role, _, _ in results.values()
        ):
            candidates = [
                element
                for element in remaining
                if element.id not in results
                and len(element.content.split()) <= 25
                and element.fontSize >= max_font_size * 0.40
            ]

            if candidates:
                subtitle = max(
                    candidates,
                    key=lambda element: element.fontSize,
                )

                results[subtitle.id] = (
                    "subheadline",
                    0.72,
                    "Inferred from text length and relative font size.",
                )

        # Classify everything else.
        for element in remaining:
            if element.id in results:
                continue

            word_count = len(element.content.split())
            text_length = len(element.content.strip())

            if word_count > 20 or text_length > 120:
                results[element.id] = (
                    "body",
                    0.85,
                    "Long-form text identified as body content.",
                )

            elif element.fontSize <= max_font_size * 0.50:
                results[element.id] = (
                    "body",
                    0.65,
                    "Smaller text identified as supporting content.",
                )

            else:
                results[element.id] = (
                    "unknown",
                    0.45,
                    "Text role is ambiguous.",
                )

        return results


    def _classify_images(
        self,
        image_entries: list[ElementEntry],
    ) -> dict[str, tuple[ElementRole, float, str]]:
        results = {}

        if not image_entries:
            return results

        largest_image = max(
            image_entries,
            key=lambda item: item[0].width * item[0].height,
        )[0]

        for element, _ in image_entries:
            if element.id == largest_image.id:
                results[element.id] = (
                    "hero_media",
                    0.90,
                    "Largest image by canvas area.",
                )
            else:
                results[element.id] = (
                    "supporting_media",
                    0.80,
                    "Additional image element.",
                )

        return results

    def _classify_shape(
        self,
        element: (
            RectangleElement
            | CircleElement
            | LineElement
            | IconElement
        ),
        canvas: CanvasDocument,
    ) -> tuple[ElementRole, float, str]:
        name = element.name.lower().replace("_", " ")

        if isinstance(element, (LineElement, IconElement)):
            return (
                "accent_or_container",
                0.85,
                "Line or icon treated as a decorative accent.",
            )

        area_ratio = (
            element.width * element.height
        ) / (
            canvas.width * canvas.height
        )

        if (
            area_ratio >= 0.12
            or any(word in name for word in self.CONTAINER_WORDS)
        ):
            return (
                "accent_or_container",
                0.85,
                "Large shape or container-like element.",
            )

        return (
            "accent_or_container",
            0.70,
            "Small decorative shape.",
        )