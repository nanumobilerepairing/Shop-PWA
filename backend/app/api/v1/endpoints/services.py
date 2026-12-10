from typing import List

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_authorized_staff, require_owner
from app.core.exceptions import ConflictError, NotFoundError
from app.db.session import get_db
from app.models.service_category import ServiceCategory
from app.schemas.auth import StaffProfileResponse
from app.schemas.repair import (
    ServiceCategoryCreate,
    ServiceCategoryResponse,
    ServiceCategoryUpdate,
)
from app.services.audit_service import AuditService

router = APIRouter(prefix="/services", tags=["Service Categories"])


@router.get("", response_model=List[ServiceCategoryResponse])
def list_service_categories(
    active_only: bool = Query(default=True),
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> List[ServiceCategoryResponse]:
    stmt = select(ServiceCategory)
    if active_only:
        stmt = stmt.where(ServiceCategory.is_active.is_(True))
    stmt = stmt.order_by(ServiceCategory.id.asc())
    return [ServiceCategoryResponse.model_validate(c) for c in db.execute(stmt).scalars().all()]


@router.post("", response_model=ServiceCategoryResponse, status_code=status.HTTP_201_CREATED)
def create_service_category(
    payload: ServiceCategoryCreate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_authorized_staff),
) -> ServiceCategoryResponse:
    existing = db.execute(
        select(ServiceCategory).where(ServiceCategory.service_name.ilike(payload.service_name.strip()))
    ).scalar_one_or_none()
    if existing:
        raise ConflictError(f"Service category '{payload.service_name.strip()}' already exists")

    cat = ServiceCategory(
        service_name=payload.service_name.strip(),
        description=payload.description,
        default_price=payload.default_price,
        is_active=payload.is_active,
    )
    db.add(cat)
    db.flush()
    AuditService(db).record(
        actor_id=current_user.id,
        entity_type="service_category",
        entity_id=cat.id,
        action="create",
        new_values={"service_name": cat.service_name},
    )
    db.commit()
    db.refresh(cat)
    return ServiceCategoryResponse.model_validate(cat)


@router.patch("/{category_id}", response_model=ServiceCategoryResponse)
def update_service_category(
    category_id: int,
    payload: ServiceCategoryUpdate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_owner),
) -> ServiceCategoryResponse:
    cat = db.execute(select(ServiceCategory).where(ServiceCategory.id == category_id)).scalar_one_or_none()
    if not cat:
        raise NotFoundError("Service category not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(cat, field, val.strip() if field == "service_name" and val else val)
    AuditService(db).record(
        actor_id=current_user.id,
        entity_type="service_category",
        entity_id=cat.id,
        action="update",
        new_values=update_data,
    )
    db.commit()
    db.refresh(cat)
    return ServiceCategoryResponse.model_validate(cat)
