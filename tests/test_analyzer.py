
import pytest

from app.schemas.canvas import CanvasDocument
from app.services.canvas_analyzer import CanvasAnalyzer


def make_text(
    element_id: str,
    name: str,
    content: str,
    font_size: float,
    y: float = 40,
):
    return {
        "id": element_id,
        "type": "text",
        "name": name,
        "x": 40,
        "y": y,
        "width": 300,
        "height": 60,
        "rotation": 0,
        "opacity": 1,
        "visible": True,
        "locked": False,
        "content": content,
        "fontFamily": "Inter",
        "fontSize": font_size,
        "fontWeight": "bold",
        "fontStyle": "normal",
        "textDecoration": "none",
        "textAlign": "left",
        "lineHeight": 1.4,
        "color": "#111827",
    }


def make_image(element_id: str):
    return {
        "id": element_id,
        "type": "image",
        "name": "Hero Image",
        "x": 300,
        "y": 40,
        "width": 250,
        "height": 250,
        "rotation": 0,
        "opacity": 1,
        "visible": True,
        "locked": False,
        "src": "image_1",
        "fit": "cover",
    }


def test_analyzer_identifies_named_semantic_roles():
    canvas = CanvasDocument(
        width=600,
        height=350,
        elements=[
            make_text(
                "heading-1",
                "Headline",
                "Create Something Amazing",
                36,
            ),
            make_text(
                "subtitle-1",
                "Subtitle",
                "Design your ideas beautifully",
                20,
                110,
            ),
            make_text(
                "body-1",
                "Body",
                "This is supporting paragraph content.",
                14,
                170,
            ),
            make_image("image-1"),
        ],
    )

    result = CanvasAnalyzer().analyze(canvas)

    roles = {
        element.element_id: element.role
        for element in result.elements
    }

    assert roles["heading-1"] == "headline"
    assert roles["subtitle-1"] == "subheadline"
    assert roles["body-1"] == "body"
    assert roles["image-1"] == "hero_media"

    assert result.has_headline is True
    assert result.has_subheadline is True
    assert result.has_hero_media is True


def test_analyzer_infers_text_hierarchy():
    canvas = CanvasDocument(
        width=600,
        height=350,
        elements=[
            make_text(
                "text-1",
                "Text 1",
                "Make Something Amazing",
                40,
                30,
            ),
            make_text(
                "text-2",
                "Text 2",
                "Bring your creative ideas to life",
                20,
                100,
            ),
            make_text(
                "text-3",
                "Text 3",
                "This is a longer paragraph that contains "
                "supporting information for the design.",
                14,
                180,
            ),
        ],
    )

    result = CanvasAnalyzer().analyze(canvas)

    roles = {
        element.element_id: element.role
        for element in result.elements
    }

    assert roles["text-1"] == "headline"
    assert roles["text-2"] == "subheadline"
    assert roles["text-3"] == "body"


def test_analyzer_identifies_largest_image_as_hero():
    canvas = CanvasDocument(
        width=600,
        height=350,
        elements=[
            make_image("large-image"),
            {
                **make_image("small-image"),
                "width": 80,
                "height": 80,
            },
        ],
    )

    result = CanvasAnalyzer().analyze(canvas)

    roles = {
        element.element_id: element.role
        for element in result.elements
    }

    assert roles["large-image"] == "hero_media"
    assert roles["small-image"] == "supporting_media"


def test_analyzer_handles_nested_groups():
    group = {
        "id": "group-1",
        "type": "group",
        "name": "Content Group",
        "x": 0,
        "y": 0,
        "width": 300,
        "height": 150,
        "rotation": 0,
        "opacity": 1,
        "visible": True,
        "locked": False,
        "children": [
            make_text(
                "nested-heading",
                "Headline",
                "Nested Heading",
                32,
            )
        ],
    }

    canvas = CanvasDocument(
        width=600,
        height=350,
        elements=[group],
    )

    result = CanvasAnalyzer().analyze(canvas)

    nested = next(
        element
        for element in result.elements
        if element.element_id == "nested-heading"
    )

    assert nested.role == "headline"
    assert nested.parent_id == "group-1"


def test_analyzer_reports_missing_content():
    canvas = CanvasDocument(
        width=600,
        height=350,
        elements=[],
    )

    result = CanvasAnalyzer().analyze(canvas)

    assert result.has_headline is False
    assert result.has_subheadline is False
    assert result.has_hero_media is False
    assert len(result.notes) >= 3
