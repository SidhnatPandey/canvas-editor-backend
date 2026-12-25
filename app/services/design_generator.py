
# from app.config import settings
# from app.prompts.design_prompts import (
#     SYSTEM_PROMPT,
#     build_design_user_prompt,
# )
# from app.schemas.canvas import CanvasDocument
# from app.schemas.design import SuggestionResponse
# from app.services.ai_provider import AIProvider
# from app.services.canvas_analyzer import CanvasAnalyzer
# from app.services.provider_factory import get_ai_provider


# class DesignGenerator:
#     """
#     Generates three distinct canvas design suggestions
#     using the configured AI provider.
#     """

#     EXPECTED_ARCHETYPES = {
#         "split_editorial",
#         "framed_card",
#         "bold_minimalist",
#     }

#     def __init__(
#         self,
#         provider: AIProvider | None = None,
#         analyzer: CanvasAnalyzer | None = None,
#     ):
#         self.provider = provider or get_ai_provider()
#         self.analyzer = analyzer or CanvasAnalyzer()

#     def _get_layout_model(self) -> str:
#         """Return the layout model configured for the active provider."""

#         if settings.AI_PROVIDER == "openrouter":
#             model = settings.OPENROUTER_LAYOUT_MODEL

#         elif settings.AI_PROVIDER == "groq":
#             model = settings.GROQ_LAYOUT_MODEL

#         else:
#             raise ValueError(
#                 f"Unsupported AI provider: {settings.AI_PROVIDER}"
#             )

#         if not model or model.startswith("your_"):
#             raise ValueError(
#                 "Layout model is not configured. "
#                 "Check your backend .env file."
#             )

#         return model

#     async def generate_suggestions(
#         self,
#         canvas: CanvasDocument,
#         instruction: str | None = None,
#     ) -> SuggestionResponse:
#         """
#         Analyze the original canvas and generate three
#         distinct design suggestions.
#         """

#         # 1. Analyze the existing canvas.
#         analysis = self.analyzer.analyze(canvas)

#         # 2. Prepare the AI input.
#         user_prompt = build_design_user_prompt(
#             canvas=canvas.model_dump(mode="json"),
#             analysis=analysis.model_dump(mode="json"),
#             instruction=instruction,
#         )

#         # 3. Select the configured layout model.
#         model = self._get_layout_model()

#         # 4. Generate suggestions using the AI provider.
#         ai_response = await self.provider.generate_json(
#             system_prompt=SYSTEM_PROMPT,
#             user_prompt=user_prompt,
#             model=model,
#         )

#         # 5. Validate the response against our Pydantic schema.
#         result = SuggestionResponse.model_validate(ai_response)

#         # 6. Ensure all three design archetypes are different
#         # and that none of the required archetypes is missing.
#         actual_archetypes = {
#             suggestion.archetype
#             for suggestion in result.suggestions
#         }

#         if actual_archetypes != self.EXPECTED_ARCHETYPES:
#             raise ValueError(
#                 "AI must generate exactly one suggestion for each "
#                 "required archetype: "
#                 f"{sorted(self.EXPECTED_ARCHETYPES)}. "
#                 f"Received: {sorted(actual_archetypes)}"
#             )

#         return result


from app.config import settings
from app.prompts.design_prompts import (
    SYSTEM_PROMPT,
    build_design_user_prompt,
)
from app.schemas.canvas import CanvasDocument
from app.schemas.design import SuggestionResponse
from app.services.ai_provider import AIProvider
from app.services.canvas_analyzer import CanvasAnalyzer
from app.services.layout_validator import LayoutValidator
from app.services.provider_factory import get_ai_provider


class DesignGenerator:
    """
    Generates three distinct canvas design suggestions
    using the configured AI provider.
    """

    EXPECTED_ARCHETYPES = {
        "split_editorial",
        "framed_card",
        "bold_minimalist",
    }

    def __init__(
        self,
        provider: AIProvider | None = None,
        analyzer: CanvasAnalyzer | None = None,
        validator: LayoutValidator | None = None,
    ):
        self.provider = provider or get_ai_provider()
        self.analyzer = analyzer or CanvasAnalyzer()
        self.validator = validator or LayoutValidator()

    def _get_layout_model(self) -> str:
        """Return the layout model configured for the active provider."""

        if settings.AI_PROVIDER == "openrouter":
            model = settings.OPENROUTER_LAYOUT_MODEL

        elif settings.AI_PROVIDER == "groq":
            model = settings.GROQ_LAYOUT_MODEL

        else:
            raise ValueError(
                f"Unsupported AI provider: {settings.AI_PROVIDER}"
            )

        if not model or model.startswith("your_"):
            raise ValueError(
                "Layout model is not configured. "
                "Check your backend .env file."
            )

        return model

    async def generate_suggestions(
        self,
        canvas: CanvasDocument,
        instruction: str | None = None,
    ) -> SuggestionResponse:
        """
        Analyze the original canvas, generate three suggestions,
        and validate them before returning the response.
        """

        # 1. Analyze the existing canvas.
        analysis = self.analyzer.analyze(canvas)

        # 2. Prepare the AI input.
        user_prompt = build_design_user_prompt(
            canvas=canvas.model_dump(mode="json"),
            analysis=analysis.model_dump(mode="json"),
            instruction=instruction,
        )

        # 3. Select the configured layout model.
        model = self._get_layout_model()

        # 4. Generate suggestions using the AI provider.
        ai_response = await self.provider.generate_json(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
            model=model,
        )

        # 5. Validate the AI response against the Pydantic schema.
        result = SuggestionResponse.model_validate(ai_response)

        # 6. Ensure all three required archetypes are present.
        actual_archetypes = {
            suggestion.archetype
            for suggestion in result.suggestions
        }

        if actual_archetypes != self.EXPECTED_ARCHETYPES:
            raise ValueError(
                "AI must generate exactly one suggestion for each "
                "required archetype: "
                f"{sorted(self.EXPECTED_ARCHETYPES)}. "
                f"Received: {sorted(actual_archetypes)}"
            )

        # 7. Validate generated layouts against the original canvas.
        validated_result = self.validator.validate(
            original_canvas=canvas,
            response=result,
        )

        # 8. Return only validated suggestions.
        return validated_result
