from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.auth import StaffProfileResponse
from app.schemas.customer import CustomerCreate, CustomerResponse, CustomerUpdate
from app.schemas.device import DeviceResponse
from app.schemas.pagination import PaginatedResponse
from app.schemas.repair import RepairResponse
from app.services.customer_service import CustomerService
from app.services.device_service import DeviceService
from app.services.repair_service import RepairJobService

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("", response_model=PaginatedResponse[CustomerResponse])
def list_customers(
    search: Optional[str] = Query(default=None),
    phone: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> PaginatedResponse[CustomerResponse]:
    items, total = CustomerService(db).list_customers(search=search, phone=phone, page=page, page_size=page_size)
    return PaginatedResponse(items=items, page=page, page_size=page_size, total=total)


@router.get("/export/pdf")
def export_customers_pdf(
    month: Optional[int] = Query(default=None, ge=1, le=12),
    year: Optional[int] = Query(default=None, ge=2000, le=2100),
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> Response:
    content, filename = CustomerService(db).export_customers_pdf(month=month, year=year, search=search)
    return Response(
        content=content,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("", response_model=CustomerResponse, status_code=status.HTTP_201_CREATED)
def create_customer(
    payload: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(get_current_user),
) -> CustomerResponse:
    return CustomerService(db).create_customer(payload, actor_id=current_user.id)


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: UUID,
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> CustomerResponse:
    return CustomerService(db).get_customer(customer_id)


@router.patch("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: UUID,
    payload: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(get_current_user),
) -> CustomerResponse:
    return CustomerService(db).update_customer(customer_id, payload, actor_id=current_user.id)


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(
    customer_id: UUID,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(get_current_user),
) -> None:
    CustomerService(db).soft_delete_customer(customer_id, actor_id=current_user.id)


@router.get("/{customer_id}/repairs", response_model=List[RepairResponse])
def get_customer_repairs(
    customer_id: UUID,
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> List[RepairResponse]:
    return RepairJobService(db).list_customer_repairs(customer_id)


@router.get("/{customer_id}/devices", response_model=List[DeviceResponse])
def get_customer_devices(
    customer_id: UUID,
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> List[DeviceResponse]:
    return DeviceService(db).list_customer_devices(customer_id)
