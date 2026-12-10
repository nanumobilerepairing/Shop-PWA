from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_authorized_staff
from app.db.session import get_db
from app.schemas.auth import StaffProfileResponse
from app.schemas.catalogue import ModelCreate, ModelResponse, ModelUpdate
from app.schemas.pagination import PaginatedResponse
from app.services.catalogue_service import CatalogueService

router = APIRouter(prefix="/models", tags=["Mobile Catalogue"])


@router.get("", response_model=PaginatedResponse[ModelResponse])
def search_models(
    brand_id: Optional[int] = Query(default=None, gt=0),
    search: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> PaginatedResponse[ModelResponse]:
    items, total = CatalogueService(db).search_models(
        brand_id=brand_id, search=search, page=page, page_size=page_size
    )
    return PaginatedResponse(items=items, page=page, page_size=page_size, total=total)


@router.post("", response_model=ModelResponse, status_code=status.HTTP_201_CREATED)
def create_model(
    payload: ModelCreate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(get_current_user),
) -> ModelResponse:
    return CatalogueService(db).create_model(payload, actor_id=current_user.id)


@router.patch("/{model_id}", response_model=ModelResponse)
def update_model(
    model_id: int,
    payload: ModelUpdate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_authorized_staff),
) -> ModelResponse:
    return CatalogueService(db).update_model(model_id, payload, actor_id=current_user.id)
