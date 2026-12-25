
import pytest

from app.schemas.canvas import (
    CanvasDocument,
    RectangleElement,
    TextElement,
)
from app.schemas.design import (
    DesignSuggestion,
    SuggestionResponse,
)
from app.services.layout_validator import LayoutValidator


def make_text(
    element_id="headline-1",
    content="Create Something Amazing",
    x=50,
    y=50,
    width=250,
    height=60,
):
    return TextElement(
        id=element_id,
        type="text",
        name="Headline",
        x=x,
        y=y,
        width=width,
        height=height,
        rotation=0,
        opacity=1,
        visible=True,
        locked=False,
        content=content,
        fontFamily="Arial",
        fontSize=36,
        fontWeight="bold",
        fontStyle="normal",
        textDecoration="none",
        textAlign="left",
        lineHeight=1.2,
        color="#000000",
    )


def make_rectangle(element_id="ai-deco-1", x=10, y=10):
    return RectangleElement(
        id=element_id,
        type="rectangle",
        name="Decorative Shape",
        x=x,
        y=y,
        width=100,
        height=100,
        rotation=0,
        opacity=1,
        visible=True,
        locked=False,
        fill="#eeeeee",
        stroke="#000000",
        strokeWidth=0,
        borderRadius=10,
    )


def make_response(elements):
    archetypes = [
        "split_editorial",
        "framed_card",
        "bold_minimalist",
    ]

    suggestions = [
        DesignSuggestion(
            id=f"design-{index}",
            title=f"Design {index}",
            archetype=archetype,
            description="Test design",
            elements=elements,
        )
        for index, archetype in enumerate(archetypes, start=1)
    ]

    return SuggestionResponse(suggestions=suggestions)


def make_canvas(elements):
    return CanvasDocument(
        width=600,
        height=350,
        elements=elements,
    )


def test_validator_preserves_original_elements():
    original = make_text()
    canvas = make_canvas([original])

    response = make_response([original])

    result = LayoutValidator().validate(canvas, response)

    for suggestion in result.suggestions:
        assert any(
            element.id == "headline-1"
            for element in suggestion.elements
        )


def test_validator_rejects_missing_original_elements():
    original = make_text()
    canvas = make_canvas([original])

    response = make_response([
        make_text(element_id="different-id")
    ])

    with pytest.raises(ValueError, match="removed original elements"):
        LayoutValidator().validate(canvas, response)


def test_validator_rejects_modified_original_text():
    original = make_text(content="Original headline")
    canvas = make_canvas([original])

    modified = make_text(content="Modified headline")
    response = make_response([modified])

    with pytest.raises(ValueError, match="text content was changed"):
        LayoutValidator().validate(canvas, response)


def test_validator_clamps_element_geometry():
    original = make_text()
    canvas = make_canvas([original])

    generated = make_text(
        x=-20,
        y=330,
        width=700,
        height=60,
    )

    response = make_response([generated])

    result = LayoutValidator().validate(canvas, response)

    validated = result.suggestions[0].elements[0]

    assert validated.x == 0
    assert validated.y == 290
    assert validated.width == 600
    assert validated.height == 60


def test_validator_places_decorative_shapes_first():
    original = make_text()
    decoration = make_rectangle()

    canvas = make_canvas([original])
    response = make_response([original, decoration])

    result = LayoutValidator().validate(canvas, response)

    elements = result.suggestions[0].elements

    assert elements[0].id == "ai-deco-1"
    assert elements[1].id == "headline-1"


def test_validator_rejects_more_than_two_decorative_shapes():
    original = make_text()

    decorations = [
        make_rectangle("ai-deco-1"),
        make_rectangle("ai-deco-2"),
        make_rectangle("ai-deco-3"),
    ]

    canvas = make_canvas([original])
    response = make_response([original, *decorations])

    with pytest.raises(
        ValueError,
        match="more than two new decorative elements",
    ):
        LayoutValidator().validate(canvas, response)


def test_validator_rejects_invalid_decorative_id():
    original = make_text()

    invalid_decoration = make_rectangle(
        element_id="new-shape-1"
    )

    canvas = make_canvas([original])
    response = make_response([original, invalid_decoration])

    with pytest.raises(ValueError, match="must use"):
        LayoutValidator().validate(canvas, response)


def test_validator_rejects_overlapping_text_elements():
    first = make_text(
        element_id="text-1",
        x=50,
        y=50,
        width=200,
        height=60,
    )

    second = make_text(
        element_id="text-2",
        content="Another heading",
        x=100,
        y=70,
        width=200,
        height=60,
    )

    canvas = make_canvas([first, second])
    response = make_response([first, second])

    with pytest.raises(ValueError, match="Text elements overlap"):
        LayoutValidator().validate(canvas, response)
