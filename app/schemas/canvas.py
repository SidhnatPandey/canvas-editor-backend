from __future__ import annotations

from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field


class CanvasBaseModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )


class BaseElement(CanvasBaseModel):
    id: str = Field(min_length=1, max_length=128)
    name: str = Field(min_length=1, max_length=256)

    x: float
    y: float
    width: float = Field(gt=0)
    height: float = Field(gt=0)

    rotation: float = 0
    opacity: float = Field(default=1, ge=0, le=1)
    visible: bool = True
    locked: bool = False


class TextElement(BaseElement):
    type: Literal["text"]

    content: str
    fontFamily: str
    fontSize: float = Field(gt=0)
    fontWeight: Literal["normal", "bold"]
    fontStyle: Literal["normal", "italic"]
    textDecoration: Literal["none", "underline"]
    textAlign: Literal["left", "center", "right"]
    lineHeight: float = Field(gt=0)
    color: str


class RectangleElement(BaseElement):
    type: Literal["rectangle"]

    fill: str
    stroke: str
    strokeWidth: float = Field(ge=0)
    borderRadius: float = Field(ge=0)


class CircleElement(BaseElement):
    type: Literal["circle"]

    fill: str
    stroke: str
    strokeWidth: float = Field(ge=0)
    borderRadius: float = Field(ge=0)


class LineElement(BaseElement):
    type: Literal["line"]

    stroke: str
    strokeWidth: float = Field(ge=0)


class ImageElement(BaseElement):
    type: Literal["image"]

    # In API payloads, this can be an image placeholder such as "image_1".
    # The frontend restores the original data URL when applying a suggestion.
    src: str
    fit: Literal["cover", "contain", "fill"]


class IconElement(BaseElement):
    type: Literal["icon"]

    iconName: str
    color: str


class GroupElement(BaseElement):
    type: Literal["group"]

    children: list["CanvasElement"]


CanvasElement = Annotated[
    Union[
        TextElement,
        RectangleElement,
        CircleElement,
        LineElement,
        ImageElement,
        IconElement,
        GroupElement,
    ],
    Field(discriminator="type"),
]

# Resolve the recursive GroupElement -> CanvasElement reference.
GroupElement.model_rebuild()


class CanvasDocument(CanvasBaseModel):
    width: float = Field(gt=0)
    height: float = Field(gt=0)
    elements: list[CanvasElement]