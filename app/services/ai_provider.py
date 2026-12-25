from abc import ABC, abstractmethod
from typing import Any

class AIProvider(ABC):
    """
    Common interface for AI providers.
    OpenRouter and Groq will implement this interface.
    """

    @abstractmethod
    async def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str,
    ) -> dict[str, Any]:
        """
        Generate a JSON response from an AI model.
        """
        raise NotImplementedError