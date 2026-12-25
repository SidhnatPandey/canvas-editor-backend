import json
from typing import Any

from openai import AsyncOpenAI, APIError

from app.config import settings
from app.services.ai_provider import AIProvider

class OpenRouterProvider(AIProvider):

    def __init__(self):
        if not settings.OPENROUTER_API_KEY:
            raise ValueError(
                "OPENROUTER_API_KEY is missing."
                "Add it to your environment file."
            )
        self.client = AsyncOpenAI(
            api_key = settings.OPENROUTER_API_KEY,
            base_url=settings.OPENROUTER_BASE_URL
        )

    async def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        model: str
    ) -> dict[str, Any]:

        if not model:
            raise ValueError(
                "OpenRouter model is not configured."
            )

        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_prompt
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.7,
            )

            content = response.choices[0].message.content

            if not content:
                raise ValueError(
                    "OpenRouter returned an empty response."
                )

            parsed_response = json.loads(content)

            if not isinstance(parsed_response, dict):
                raise ValueError(
                    "AI response must be a JSON object."
                )
            return parsed_response
        except APIError as exc:
            raise RuntimeError(
                f"OpenRouter API request failed: {exc}"
            ) from exc

    async def close(self):
        await self.client.close()