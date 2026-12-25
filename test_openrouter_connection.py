import asyncio
from openai import AsyncOpenAI
from app.config import settings

async def main():
    client = AsyncOpenAI(
        api_key=settings.OPENROUTER_API_KEY,
        base_url=settings.OPENROUTER_BASE_URL,
    )

    try:
        response = await client.chat.completions.create(
            model=settings.OPENROUTER_LAYOUT_MODEL,
            messages=[
                {"role": "user", "content": "Reply with a JSON object containing a message field saying hello."}
            ],
        )

        print("SUCCESS: OpenRouter connection works.")
        print("Response:", response.choices[0].message.content)

    except Exception as exc:
        print("FAILED:", type(exc).__name__)
        print("Details:", str(exc))

    finally:
        await client.close()

asyncio.run(main())
