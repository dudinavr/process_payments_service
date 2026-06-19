
from app.db.models import Payment, OutboxEvent, PaymentStatus
from app.db.repositories import PaymentRepo


class PaymentService:
    def __init__(self, session):
        self.payment_repo = PaymentRepo(session=session)
        self.db_session = session

    @staticmethod
    def _build_payment_event(payment: Payment):
        return {
            "payment_id": payment.id,
            "amount": str(payment.amount),
            "currency": payment.currency.value,
            "status": payment.status,
            "webhook_url": payment.webhook_url,
            "created_at": payment.created_at.isoformat(),
        }

    async def create_payment(self, data, idempotency_key: str):
        existing = await self.payment_repo.get_one_or_none(
            idempotency_key=idempotency_key
        )

        if existing:
            return existing

        payment = Payment(
            amount=data.amount,
            currency=data.currency,
            description=data.description,
            meta=data.metadata,
            webhook_url=data.webhook_url,
            status=PaymentStatus.PENDING.value,
            idempotency_key=idempotency_key,
        )

        self.db_session.add(payment)
        await self.db_session.flush()

        event = OutboxEvent(
            payment_id=payment.id,
            status="pending",
            payload=self._build_payment_event(payment),
        )

        self.db_session.add(event)

        await self.payment_repo.session.commit()

        return payment
