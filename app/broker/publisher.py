import asyncio

from app.db.base import SessionLocal
from advanced_alchemy.filters import LimitOffset
from app.db.models import OutboxStatus
from app.db.repositories import OutboxEventRepo
from .client import RabbitMQClient


async def publish_loop():
    rabbit = RabbitMQClient()
    await rabbit.connect()
    await rabbit.setup()

    while True:
        async with SessionLocal() as session:
            events = await OutboxEventRepo(session=session).list(
                LimitOffset(limit=10, offset=0),
                status=OutboxStatus.PENDING,
            )

            for event in events:
                try:
                    await rabbit.publish(
                        routing_key="payments.new",
                        payload=event.payload,
                    )

                    event.status = OutboxStatus.PUBLISHED

                except Exception as e:
                    event.publish_attempts += 1
                    event.last_error = str(e)

            await session.commit()

        await asyncio.sleep(2)


if __name__ == "__main__":
    asyncio.run(publish_loop())
