from decimal import Decimal
from enum import Enum
from pydantic import BaseModel, ConfigDict
from typing import Any
from datetime import datetime


class Currency(str, Enum):
    RUB = "RUB"
    USD = "USD"
    EUR = "EUR"


class PaymentCreateRequest(BaseModel):
    amount: Decimal
    currency: Currency
    description: str | None = None
    metadata: dict[str, Any] | None = None
    webhook_url: str | None = None


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    amount: Decimal
    currency: Currency
    created_at: datetime
