from typing import Literal
from pydantic import Field
from app.schemas.canvas import CanvasBaseModel

ElementRole = Literal[
    "headline",
    "subheadline",
    "body",
    "hero_media",
    "supporting_media",
    "accent_or_container",
    "unknown",
]

class AnalyzedElement(CanvasBaseModel):
    element_id: str
    element_type: str
    role: ElementRole

    confidence: float = Field(ge=0, le=1)
    reason: str

    x: float
    y: float
    width: float
    height: float

    parent_id: str | None = None

class CanvasAnalysis(CanvasBaseModel):
    canvas_width: float
    canvas_height: float

    elements: list[AnalyzedElement]

    text_hierarchy: list[str]
    element_counts: dict[str, int]

    has_headline: bool
    has_subheadline: bool
    has_hero_media: bool

    notes: list[str] = Field(default_factory=list)