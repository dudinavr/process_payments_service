from fastapi import APIRouter, Depends, Header, HTTPException

from app.api.dependencies import DBSessionDep
from app.services.payment_service import PaymentService
from app.db.repositories import PaymentRepo
from .schemas import PaymentCreateRequest, PaymentResponse
from app.db.models import Payment
from app.api.auth import get_api_key


payment_router = APIRouter(
    prefix="/api/v1/payments",
    tags=["payments"],
    dependencies=[Depends(get_api_key)],
)


@payment_router.post("", status_code=202, response_model=PaymentResponse)
async def create_payment(
    db_session: DBSessionDep,
    body: PaymentCreateRequest,
    idempotency_key: str = Header(None, alias="Idempotency-Key"),
) -> Payment:
    if not idempotency_key:
        raise HTTPException(status_code=400, detail="Idempotency-Key required")

    service = PaymentService(db_session)

    return await service.create_payment(body, idempotency_key)


@payment_router.get("/{payment_id}", response_model=PaymentResponse)
async def get_payment(payment_id: int, db_session: DBSessionDep) -> Payment:

    payment_repo = PaymentRepo(session=db_session)
    payment = await payment_repo.get_one_or_none(id=payment_id)

    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")

    return payment
