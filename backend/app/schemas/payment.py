from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import Dict, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class PaymentMethod(str, Enum):
    CASH = "cash"
    UPI = "upi"
    BANK_TRANSFER = "bank_transfer"
    CARD = "card"
    OTHER = "other"


class PaymentCreate(BaseModel):
    repair_id: UUID
    amount: Decimal = Field(..., gt=Decimal("0.00"))
    payment_method: PaymentMethod = PaymentMethod.CASH
    reference_number: Optional[str] = Field(default=None, max_length=100)
    idempotency_key: Optional[str] = Field(default=None, max_length=120)
    notes: Optional[str] = None
    paid_at: Optional[datetime] = None


class PaymentRefundCreate(BaseModel):
    amount: Decimal = Field(..., gt=Decimal("0.00"))
    payment_method: PaymentMethod = PaymentMethod.CASH
    reference_number: Optional[str] = Field(default=None, max_length=100)
    idempotency_key: Optional[str] = Field(default=None, max_length=120)
    notes: str = Field(..., min_length=3, max_length=500)


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    repair_id: UUID
    repair_reference: Optional[str] = None
    customer_name: Optional[str] = None
    amount: Decimal
    transaction_type: str
    payment_method: str
    reference_number: Optional[str] = None
    idempotency_key: Optional[str] = None
    related_payment_id: Optional[UUID] = None
    notes: Optional[str] = None
    paid_at: datetime
    created_by: Optional[UUID] = None
    created_at: datetime


class PaymentSummaryResponse(BaseModel):
    today_collections: Decimal
    monthly_collections: Decimal
    yearly_collections: Decimal
    total_refunds: Decimal
    total_outstanding_balance: Decimal
    method_breakdown: Dict[str, Decimal]
