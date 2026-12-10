from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_authorized_staff
from app.db.session import get_db
from app.schemas.auth import StaffProfileResponse
from app.schemas.pagination import PaginatedResponse
from app.schemas.payment import PaymentResponse
from app.schemas.repair import (
    RepairCreate,
    RepairResponse,
    RepairStatusHistoryResponse,
    RepairStatusUpdate,
    RepairUpdate,
)
from app.services.payment_service import PaymentService
from app.services.repair_service import RepairJobService

router = APIRouter(prefix="/repairs", tags=["Repairs"])


@router.get("", response_model=PaginatedResponse[RepairResponse])
def list_repairs(
    search: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    active_only: bool = Query(default=False),
    brand_id: Optional[int] = Query(default=None, gt=0),
    model_id: Optional[int] = Query(default=None, gt=0),
    category_id: Optional[int] = Query(default=None, gt=0),
    payment_status: Optional[str] = Query(default=None),
    payment_method: Optional[str] = Query(default=None),
    received_from: Optional[datetime] = Query(default=None),
    received_to: Optional[datetime] = Query(default=None),
    completed_from: Optional[datetime] = Query(default=None),
    completed_to: Optional[datetime] = Query(default=None),
    delivered_from: Optional[datetime] = Query(default=None),
    delivered_to: Optional[datetime] = Query(default=None),
    min_amount: Optional[Decimal] = Query(default=None),
    max_amount: Optional[Decimal] = Query(default=None),
    min_balance: Optional[Decimal] = Query(default=None),
    max_balance: Optional[Decimal] = Query(default=None),
    sort_by: str = Query(default="newest"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> PaginatedResponse[RepairResponse]:
    items, total = RepairJobService(db).list_repairs(
        search=search,
        status=status_filter,
        active_only=active_only,
        brand_id=brand_id,
        model_id=model_id,
        category_id=category_id,
        payment_status=payment_status,
        payment_method=payment_method,
        received_from=received_from,
        received_to=received_to,
        completed_from=completed_from,
        completed_to=completed_to,
        delivered_from=delivered_from,
        delivered_to=delivered_to,
        min_amount=min_amount,
        max_amount=max_amount,
        min_balance=min_balance,
        max_balance=max_balance,
        sort_by=sort_by,
        page=page,
        page_size=page_size,
    )
    return PaginatedResponse(items=items, page=page, page_size=page_size, total=total)


@router.post("", response_model=RepairResponse, status_code=status.HTTP_201_CREATED)
def create_repair(
    payload: RepairCreate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(get_current_user),
) -> RepairResponse:
    return RepairJobService(db).create_repair(payload, actor_id=current_user.id)


@router.get("/{repair_id}", response_model=RepairResponse)
def get_repair(
    repair_id: UUID,
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> RepairResponse:
    return RepairJobService(db).get_repair(repair_id)


@router.patch("/{repair_id}", response_model=RepairResponse)
def update_repair(
    repair_id: UUID,
    payload: RepairUpdate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(get_current_user),
) -> RepairResponse:
    return RepairJobService(db).update_repair(repair_id, payload, actor_id=current_user.id)


@router.delete("/{repair_id}", status_code=status.HTTP_204_NO_CONTENT)
def soft_delete_repair(
    repair_id: UUID,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_authorized_staff),
) -> None:
    RepairJobService(db).soft_delete_repair(repair_id, actor_id=current_user.id)


@router.patch("/{repair_id}/status", response_model=RepairResponse)
def change_repair_status(
    repair_id: UUID,
    payload: RepairStatusUpdate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(get_current_user),
) -> RepairResponse:
    return RepairJobService(db).change_status(repair_id, payload, actor_id=current_user.id)


@router.get("/{repair_id}/history", response_model=List[RepairStatusHistoryResponse])
def get_repair_history(
    repair_id: UUID,
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> List[RepairStatusHistoryResponse]:
    return RepairJobService(db).get_status_history(repair_id)


@router.post("/{repair_id}/restore", response_model=RepairResponse)
def restore_repair(
    repair_id: UUID,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_authorized_staff),
) -> RepairResponse:
    return RepairJobService(db).restore_repair(repair_id, actor_id=current_user.id)


@router.get("/{repair_id}/payments", response_model=List[PaymentResponse])
def get_repair_payments(
    repair_id: UUID,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_authorized_staff),
) -> List[PaymentResponse]:
    return PaymentService(db).list_repair_payments(repair_id)


@router.get("/{repair_id}/bill/pdf")
def download_repair_bill_pdf(
    repair_id: UUID,
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> Response:
    pdf_bytes, filename = RepairJobService(db).export_bill_pdf(repair_id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
