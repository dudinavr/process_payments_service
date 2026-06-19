import json
import asyncio
import random

from datetime import datetime

from app.db.base import SessionLocal
from app.db.models import Payment, PaymentStatus
from app.broker.client import RabbitMQClient
from app.services.payment_processor import PaymentProcessor
from app.services.webhook_service import WebhookService


MAX_RETRIES = 3


async def handle_message(message):
    async with message.process(requeue=False):

        payload = json.loads(message.body)

        payment_id = payload["payment_id"]

        async with SessionLocal() as session:

            processor = PaymentProcessor(session)
            payment = await processor.process(payment_id)

            if payment.webhook_url:

                webhook = WebhookService()

                await webhook.send(
                    payment.webhook_url,
                    {
                        "payment_id": payment.id,
                        "status": payment.status.value,
                    },
                )


async def main():
    rabbit = RabbitMQClient()
    await rabbit.connect()
    await rabbit.setup()

    channel = rabbit.channel

    queue = await channel.declare_queue(
        "payments.new",
        durable=True,
    )

    await queue.consume(handle_message)

    print("Consumer started")

    await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
