import asyncio

from app.config import settings
from app.services.openrouter_provider import OpenRouterProvider

async def main():
    provider = OpenRouterProvider()

    try:
        result = await provider.generate_json(
            system_prompt=(
                "You are a helpful assistant."
                "Always return a valid JSON object."
            ),
            user_prompt=(
                'Return an object with a "message" field'
                'containing "OpenRouter connected successfully".'
            ),
            model=settings.OPENROUTER_LAYOUT_MODEL,
        )
        print("OpenRouter response:")
        print(result)

    finally:
        await provider.close()

if __name__=="__main__":
    asyncio.run(main())