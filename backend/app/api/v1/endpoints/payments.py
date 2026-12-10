from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import require_authorized_staff
from app.db.session import get_db
from app.schemas.auth import StaffProfileResponse
from app.schemas.pagination import PaginatedResponse
from app.schemas.payment import (
    PaymentCreate,
    PaymentRefundCreate,
    PaymentResponse,
    PaymentSummaryResponse,
)
from app.services.payment_service import PaymentService

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.get("", response_model=PaginatedResponse[PaymentResponse])
def list_payments(
    payment_method: Optional[str] = Query(default=None),
    transaction_type: Optional[str] = Query(default=None),
    paid_from: Optional[datetime] = Query(default=None),
    paid_to: Optional[datetime] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(require_authorized_staff),
) -> PaginatedResponse[PaymentResponse]:
    items, total = PaymentService(db).list_payments(
        payment_method=payment_method,
        transaction_type=transaction_type,
        paid_from=paid_from,
        paid_to=paid_to,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse(items=items, page=page, page_size=page_size, total=total)


@router.post("", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def record_payment(
    payload: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_authorized_staff),
) -> PaymentResponse:
    return PaymentService(db).record_payment(payload, actor_id=current_user.id)


@router.get("/summary", response_model=PaymentSummaryResponse)
def get_payments_summary(
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(require_authorized_staff),
) -> PaymentSummaryResponse:
    return PaymentService(db).get_summary()


@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(
    payment_id: UUID,
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(require_authorized_staff),
) -> PaymentResponse:
    return PaymentService(db).get_payment(payment_id)


@router.post("/{payment_id}/refund", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def refund_payment(
    payment_id: UUID,
    payload: PaymentRefundCreate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_authorized_staff),
) -> PaymentResponse:
    return PaymentService(db).refund_payment(payment_id, payload, actor_id=current_user.id)
