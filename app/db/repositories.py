from advanced_alchemy.repository import SQLAlchemyAsyncRepository

from .models import Payment, OutboxEvent


class PaymentRepo(SQLAlchemyAsyncRepository[Payment]):
    model_type = Payment


class OutboxEventRepo(SQLAlchemyAsyncRepository[OutboxEvent]):
    model_type = OutboxEvent
