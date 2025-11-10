from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from decimal import Decimal
from app.database.models import PaymentStatus


class PaymentCreate(BaseModel):
    user_id: int
    subscription_id: Optional[int] = None
    amount: Decimal
    currency: str = "USD"
    payment_method: Optional[str] = None
    description: Optional[str] = None


class PaymentUpdate(BaseModel):
    status: Optional[PaymentStatus] = None
    transaction_id: Optional[str] = None


class PaymentResponse(BaseModel):
    id: int
    user_id: int
    subscription_id: Optional[int]
    amount: Decimal
    currency: str
    status: PaymentStatus
    payment_method: Optional[str]
    transaction_id: Optional[str]
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

