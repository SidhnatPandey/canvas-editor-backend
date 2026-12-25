
import pytest

from app.config import settings
from app.schemas.canvas import CanvasDocument
from app.services.design_generator import DesignGenerator


def make_canvas():
    return {
        "width": 600,
        "height": 350,
        "elements": [
            {
                "id": "headline-1",
                "type": "text",
                "name": "Headline",
                "x": 50,
                "y": 50,
                "width": 300,
                "height": 60,
                "rotation": 0,
                "opacity": 1,
                "visible": True,
                "locked": False,
                "content": "Create Something Amazing",
                "fontFamily": "Arial",
                "fontSize": 36,
                "fontWeight": "bold",
                "fontStyle": "normal",
                "textDecoration": "none",
                "textAlign": "left",
                "lineHeight": 1.2,
                "color": "#000000",
            }
        ],
    }


def make_ai_response(element_id="headline-1"):
    archetypes = [
        "split_editorial",
        "framed_card",
        "bold_minimalist",
    ]

    suggestions = []

    for index, archetype in enumerate(archetypes, start=1):
        suggestions.append({
            "id": f"design-{index}",
            "title": f"Design {index}",
            "archetype": archetype,
            "description": f"Test {archetype} layout",
            "elements": [
                {
                    "id": element_id,
                    "type": "text",
                    "name": "Headline",
                    "x": 50,
                    "y": 50,
                    "width": 300,
                    "height": 60,
                    "rotation": 0,
                    "opacity": 1,
                    "visible": True,
                    "locked": False,
                    "content": "Create Something Amazing",
                    "fontFamily": "Arial",
                    "fontSize": 36,
                    "fontWeight": "bold",
                    "fontStyle": "normal",
                    "textDecoration": "none",
                    "textAlign": "left",
                    "lineHeight": 1.2,
                    "color": "#000000",
                }
            ],
        })

    return {"suggestions": suggestions}


class MockAIProvider:
    def __init__(self, response):
        self.response = response
        self.called = False
        self.received_model = None

    async def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
    ):
        self.called = True
        self.received_model = model
        return self.response


@pytest.fixture
def configure_settings(monkeypatch):
    monkeypatch.setattr(settings, "AI_PROVIDER", "openrouter")
    monkeypatch.setattr(
        settings,
        "OPENROUTER_LAYOUT_MODEL",
        "test/layout-model",
    )


@pytest.mark.asyncio
async def test_generator_returns_three_valid_suggestions(
    configure_settings,
):
    provider = MockAIProvider(make_ai_response())

    generator = DesignGenerator(provider=provider)

    canvas = CanvasDocument.model_validate(make_canvas())

    result = await generator.generate_suggestions(
        canvas=canvas,
        instruction="Create a modern design",
    )

    assert provider.called is True
    assert provider.received_model == "test/layout-model"

    assert len(result.suggestions) == 3

    archetypes = {
        suggestion.archetype
        for suggestion in result.suggestions
    }

    assert archetypes == {
        "split_editorial",
        "framed_card",
        "bold_minimalist",
    }


@pytest.mark.asyncio
async def test_generator_rejects_duplicate_archetypes(
    configure_settings,
):
    response = make_ai_response()

    response["suggestions"][2]["archetype"] = "framed_card"

    provider = MockAIProvider(response)

    generator = DesignGenerator(provider=provider)

    canvas = CanvasDocument.model_validate(make_canvas())

    with pytest.raises(ValueError, match="exactly one suggestion"):
        await generator.generate_suggestions(canvas)


@pytest.mark.asyncio
async def test_generator_rejects_missing_original_elements(
    configure_settings,
):
    provider = MockAIProvider(
        make_ai_response(element_id="different-id")
    )

    generator = DesignGenerator(provider=provider)

    canvas = CanvasDocument.model_validate(make_canvas())

    with pytest.raises(
        ValueError,
        match="removed original elements",
    ):
        await generator.generate_suggestions(canvas)


@pytest.mark.asyncio
async def test_generator_uses_groq_layout_model(monkeypatch):
    monkeypatch.setattr(settings, "AI_PROVIDER", "groq")
    monkeypatch.setattr(
        settings,
        "GROQ_LAYOUT_MODEL",
        "test/groq-layout-model",
    )

    provider = MockAIProvider(make_ai_response())

    generator = DesignGenerator(provider=provider)

    canvas = CanvasDocument.model_validate(make_canvas())

    await generator.generate_suggestions(canvas)

    assert provider.received_model == "test/groq-layout-model"
