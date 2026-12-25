from typing import Literal

from pydantic import Field

from app.schemas.canvas import CanvasBaseModel, CanvasDocument, CanvasElement


DesignArchetype = Literal[
    "split_editorial",
    "framed_card",
    "bold_minimalist",
]


class SuggestionRequest(CanvasBaseModel):
    canvas: CanvasDocument
    instruction: str | None = Field(default=None, max_length=1000)


class DesignSuggestion(CanvasBaseModel):
    id: str
    title: str
    archetype: DesignArchetype
    description: str
    elements: list[CanvasElement]


class SuggestionResponse(CanvasBaseModel):
    suggestions: list[DesignSuggestion] = Field(
        min_length=3,
        max_length=3,
    )


class RefineRequest(CanvasBaseModel):
    original_canvas: CanvasDocument
    selected_design: DesignSuggestion
    instruction: str = Field(min_length=1, max_length=1000)


class RefineResponse(CanvasBaseModel):
    design: DesignSuggestion