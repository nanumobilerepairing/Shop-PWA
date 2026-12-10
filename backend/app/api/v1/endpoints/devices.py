from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.auth import StaffProfileResponse
from app.schemas.device import (
    DeviceCreate,
    DeviceLookupRequest,
    DeviceLookupResponse,
    DeviceResponse,
    DeviceUpdate,
)
from app.schemas.pagination import PaginatedResponse
from app.services.device_service import DeviceService

router = APIRouter(prefix="/devices", tags=["Devices"])


@router.get("", response_model=PaginatedResponse[DeviceResponse])
def list_devices(
    search: Optional[str] = Query(default=None),
    customer_id: Optional[UUID] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> PaginatedResponse[DeviceResponse]:
    items, total = DeviceService(db).list_devices(
        search=search, customer_id=customer_id, page=page, page_size=page_size
    )
    return PaginatedResponse(items=items, page=page, page_size=page_size, total=total)


@router.post("", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def register_device(
    payload: DeviceCreate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(get_current_user),
) -> DeviceResponse:
    return DeviceService(db).register_device(payload, actor_id=current_user.id)


@router.post("/lookup", response_model=DeviceLookupResponse)
def lookup_device_by_imei(
    payload: DeviceLookupRequest,
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> DeviceLookupResponse:
    return DeviceService(db).lookup_by_imei(payload.imei)


@router.get("/{device_id}", response_model=DeviceResponse)
def get_device(
    device_id: UUID,
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> DeviceResponse:
    return DeviceService(db).get_device(device_id)


@router.patch("/{device_id}", response_model=DeviceResponse)
def update_device(
    device_id: UUID,
    payload: DeviceUpdate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(get_current_user),
) -> DeviceResponse:
    return DeviceService(db).update_device(device_id, payload, actor_id=current_user.id)
