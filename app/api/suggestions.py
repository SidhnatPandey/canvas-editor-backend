
import logging

from fastapi import APIRouter, HTTPException, status

from app.schemas.design import (
    SuggestionRequest,
    SuggestionResponse,
)
from app.services.design_generator import DesignGenerator


logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/suggestions",
    response_model=SuggestionResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate AI design suggestions",
    description=(
        "Analyze an existing canvas and generate "
        "three distinct, validated design suggestions."
    ),
)
async def generate_suggestions(
    request: SuggestionRequest,
) -> SuggestionResponse:

    generator = DesignGenerator()

    try:
        result = await generator.generate_suggestions(
            canvas=request.canvas,
            instruction=request.instruction,
        )

        return result

    except (ValueError, RuntimeError) as exc:
        logger.exception("AI design generation failed")

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unable to generate valid design suggestions.",
        ) from exc

    finally:
        # Close the AI provider's HTTP client.
        close = getattr(generator.provider, "close", None)

        if callable(close):
            try:
                await close()
            except Exception:
                logger.warning(
                    "Failed to close AI provider client.",
                    exc_info=True,
                )