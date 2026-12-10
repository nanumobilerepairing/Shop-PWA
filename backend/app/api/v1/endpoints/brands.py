from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_authorized_staff
from app.db.session import get_db
from app.schemas.auth import StaffProfileResponse
from app.schemas.catalogue import BrandCreate, BrandResponse, BrandUpdate, ModelResponse
from app.schemas.pagination import PaginatedResponse
from app.services.catalogue_service import CatalogueService

router = APIRouter(prefix="/brands", tags=["Mobile Catalogue"])


@router.get("", response_model=List[BrandResponse])
def list_brands(
    search: Optional[str] = Query(default=None),
    active_only: bool = Query(default=True),
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> List[BrandResponse]:
    return CatalogueService(db).list_brands(search=search, active_only=active_only)


@router.post("", response_model=BrandResponse, status_code=status.HTTP_201_CREATED)
def create_brand(
    payload: BrandCreate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_authorized_staff),
) -> BrandResponse:
    return CatalogueService(db).create_brand(payload, actor_id=current_user.id)


@router.patch("/{brand_id}", response_model=BrandResponse)
def update_brand(
    brand_id: int,
    payload: BrandUpdate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_authorized_staff),
) -> BrandResponse:
    return CatalogueService(db).update_brand(brand_id, payload, actor_id=current_user.id)


@router.get("/{brand_id}/models", response_model=PaginatedResponse[ModelResponse])
def get_brand_models(
    brand_id: int,
    search: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> PaginatedResponse[ModelResponse]:
    items, total = CatalogueService(db).get_models_by_brand(
        brand_id=brand_id, search=search, page=page, page_size=page_size
    )
    return PaginatedResponse(items=items, page=page, page_size=page_size, total=total)
