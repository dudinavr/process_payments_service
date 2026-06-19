import json
import aio_pika

from settings import settings


class RabbitMQClient:
    def __init__(self):
        self.connection: aio_pika.RobustConnection | None = None
        self.channel: aio_pika.Channel | None = None

    async def connect(self):
        self.connection = await aio_pika.connect_robust(settings.RABBIT_QUEUE_URL)
        self.channel = await self.connection.channel()
        return self

    async def setup(self):
        await self.channel.declare_queue(
            settings.RABBIT_QUEUE_NAME,
            durable=True,
        )

        await self.channel.declare_queue(
            "payments.retry",
            durable=True,
            arguments={
                "x-message-ttl": 5000,
                "x-dead-letter-exchange": "",
                "x-dead-letter-routing-key": settings.RABBIT_QUEUE_NAME,
            },
        )

        await self.channel.declare_queue(
            "payments.dlq",
            durable=True,
        )

    async def publish(self, routing_key: str, payload: dict):
        message = aio_pika.Message(
            body=json.dumps(payload).encode(),
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )

        await self.channel.default_exchange.publish(
            message,
            routing_key=routing_key,
        )

    async def publish_retry(self, payload: dict, retry_count: int):
        payload["retry_count"] = retry_count
        await self.publish("payments.retry", payload)

    async def publish_dlq(self, payload: dict, error: str):
        payload["error"] = error
        await self.publish("payments.dlq", payload)

    async def close(self):
        if self.connection:
            await self.connection.close()
