
import asyncio
from openai import AsyncOpenAI, APIStatusError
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
                {
                    "role": "user",
                    "content": "Reply with hello."
                }
            ],
        )

        print("SUCCESS")
        print(response.choices[0].message.content)

    except APIStatusError as exc:
        print("HTTP STATUS:", exc.status_code)
        print("ERROR BODY:", exc.response.text)
        print("REQUEST ID:", exc.request_id)

    except Exception as exc:
        print("ERROR TYPE:", type(exc).__name__)
        print("ERROR:", str(exc))

    finally:
        await client.close()

asyncio.run(main())
