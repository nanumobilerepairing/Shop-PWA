from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.utils.imei_validator import validate_imei_format
from app.utils.phone_normalizer import clean_phone_input


class RepairStatus(str, Enum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class ServiceCategoryCreate(BaseModel):
    service_name: str = Field(..., min_length=1, max_length=120)
    description: Optional[str] = None
    default_price: Optional[Decimal] = Field(default=None, ge=Decimal("0.00"))
    is_active: bool = True


class ServiceCategoryUpdate(BaseModel):
    service_name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    description: Optional[str] = None
    default_price: Optional[Decimal] = Field(default=None, ge=Decimal("0.00"))
    is_active: Optional[bool] = None


class ServiceCategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    service_name: str
    description: Optional[str] = None
    default_price: Optional[Decimal] = None
    is_active: bool
    created_at: datetime


class RepairServiceItemInput(BaseModel):
    category_id: int = Field(..., gt=0)
    description: Optional[str] = None
    quantity: int = Field(default=1, ge=1, le=100)
    unit_price: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0.00"))


class RepairServiceItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    category_id: int
    category_name: Optional[str] = None
    description: Optional[str] = None
    quantity: int
    unit_price: Decimal


class InlineCustomerInput(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=150)
    phone: str = Field(..., min_length=7, max_length=30)
    alternate_phone: Optional[str] = Field(default=None, max_length=30)
    address: Optional[str] = None
    notes: Optional[str] = None

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: str) -> str:
        cleaned = clean_phone_input(v)
        if not cleaned:
            raise ValueError("Valid primary mobile number is required")
        return cleaned

    @field_validator("alternate_phone")
    @classmethod
    def validate_alt_phone(cls, v: Optional[str]) -> Optional[str]:
        return clean_phone_input(v)


class InlineDeviceInput(BaseModel):
    model_id: int = Field(..., gt=0)
    imei_1: Optional[str] = Field(default=None, max_length=30)
    imei_2: Optional[str] = Field(default=None, max_length=30)
    colour: Optional[str] = Field(default=None, max_length=60)

    @field_validator("imei_1", "imei_2")
    @classmethod
    def validate_imei(cls, v: Optional[str]) -> Optional[str]:
        return validate_imei_format(v)


class InlinePaymentInput(BaseModel):
    amount: Decimal = Field(..., gt=Decimal("0.00"))
    payment_method: str = Field(default="cash", max_length=30)
    reference_number: Optional[str] = Field(default=None, max_length=100)
    idempotency_key: Optional[str] = Field(default=None, max_length=120)
    notes: Optional[str] = None


class RepairCreate(BaseModel):
    customer_id: Optional[UUID] = None
    customer: Optional[InlineCustomerInput] = None
    device_id: Optional[UUID] = None
    device: Optional[InlineDeviceInput] = None

    estimated_amount: Optional[Decimal] = Field(default=None, ge=Decimal("0.00"))
    agreed_amount: Optional[Decimal] = Field(default=None, ge=Decimal("0.00"))
    received_at: Optional[datetime] = None

    services: List[RepairServiceItemInput] = Field(..., min_length=1)
    advance_payment: Optional[InlinePaymentInput] = None
    idempotency_key: Optional[str] = Field(default=None, max_length=120)


class RepairUpdate(BaseModel):
    estimated_amount: Optional[Decimal] = Field(default=None, ge=Decimal("0.00"))
    agreed_amount: Optional[Decimal] = Field(default=None, ge=Decimal("0.00"))
    services: Optional[List[RepairServiceItemInput]] = None
    expected_version: Optional[int] = Field(default=None, ge=1)


class RepairStatusUpdate(BaseModel):
    new_status: RepairStatus
    notes: Optional[str] = None
    expected_version: Optional[int] = Field(default=None, ge=1)


class RepairStatusHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    repair_id: UUID
    old_status: Optional[str] = None
    new_status: str
    notes: Optional[str] = None
    changed_by: Optional[UUID] = None
    changed_at: datetime


class RepairResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    repair_reference: str
    customer_id: UUID
    customer_name: str
    customer_phone: str
    device_id: UUID
    brand_id: Optional[int] = None
    brand_name: Optional[str] = None
    model_id: Optional[int] = None
    model_name: Optional[str] = None
    imei_1: Optional[str] = None
    masked_imei_1: Optional[str] = None
    device_colour: Optional[str] = None
    status: str
    estimated_amount: Optional[Decimal] = None
    agreed_amount: Optional[Decimal] = None
    total_receipts: Decimal = Decimal("0.00")
    total_refunds: Decimal = Decimal("0.00")
    net_paid: Decimal = Decimal("0.00")
    balance_due: Decimal = Decimal("0.00")
    payment_status: str = "unpaid"
    received_at: datetime
    completed_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    version: int
    created_at: datetime
    updated_at: datetime
    services: List[RepairServiceItemResponse] = []
    duplicate_device_warning: Optional[str] = None
