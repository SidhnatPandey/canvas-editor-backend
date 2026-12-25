from app.config import settings
from app.services.ai_provider import AIProvider
from app.services.openrouter_provider import OpenRouterProvider
from app.services.groq_provider import GroqProvider

def get_ai_provider() -> AIProvider:
    """
    Return the configured AI provider.
    """
    provider = settings.AI_PROVIDER.lower()

    if provider == "openrouter":
        return OpenRouterProvider()

    if provider == "groq":
        return GroqProvider()

    raise ValueError(
        f"Unsupported AI provider: {provider}"
    )