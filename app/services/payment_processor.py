import asyncio
import random
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Payment, PaymentStatus
from app.db.repositories import PaymentRepo


class PaymentProcessor:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.payment_repo = PaymentRepo(session=session)

    async def process(self, payment_id: int) -> Payment:
        payment = await self.payment_repo.get_one_or_none(id=payment_id)

        if not payment:
            raise ValueError(f"Payment {payment_id} not found")

        if payment.status != PaymentStatus.PENDING:
            return payment

        await asyncio.sleep(random.randint(2, 5))

        success = random.random() < 0.9

        payment.status = (
            PaymentStatus.SUCCEEDED
            if success
            else PaymentStatus.FAILED
        )

        payment.processed_at = datetime.utcnow()

        await self.session.commit()

        return payment