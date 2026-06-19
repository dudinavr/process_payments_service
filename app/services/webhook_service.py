import asyncio

import httpx


class WebhookService:
    MAX_RETRIES = 3
    BASE_DELAY = 2

    async def send(self, url: str, payload: dict) -> None:
        last_exception = None

        async with httpx.AsyncClient(timeout=10) as client:

            for attempt in range(self.MAX_RETRIES):
                try:
                    response = await client.post(
                        url,
                        json=payload,
                    )

                    response.raise_for_status()
                    return

                except (
                    httpx.TimeoutException,
                    httpx.NetworkError,
                    httpx.HTTPStatusError,
                ) as e:
                    last_exception = e

                    if attempt == self.MAX_RETRIES - 1:
                        raise

                    delay = self.BASE_DELAY ** (attempt + 1)

                    await asyncio.sleep(delay)

        raise last_exception