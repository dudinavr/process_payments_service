import asyncio
import aio_pika

from app.broker.consumer import handle_message
from settings import settings


async def main():
    connection = await aio_pika.connect_robust(settings.RABBIT_QUEUE_URL)
    channel = await connection.channel()

    queue = await channel.declare_queue(settings.RABBIT_QUEUE_NAME, durable=True)

    await queue.consume(handle_message)

    print("Consumer started")
    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
