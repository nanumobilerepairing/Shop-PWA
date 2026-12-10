from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_owner
from app.db.session import get_db
from app.models.shop_settings import ShopSettings
from app.schemas.auth import StaffProfileResponse
from app.schemas.settings import ShopSettingsResponse, ShopSettingsUpdate
from app.services.audit_service import AuditService
from app.utils.datetime_utils import utc_now

router = APIRouter(prefix="/settings", tags=["Shop Settings"])


def _get_or_init_settings(db: Session) -> ShopSettings:
    settings = db.execute(select(ShopSettings)).scalar_one_or_none()
    if not settings:
        settings = ShopSettings(
            shop_name="Nanu Mobile Repairing",
            phone="088080 90800",
            address="98/A, Charari, Lal Bangla, J K Puri, Kanpur, Uttar Pradesh 208007",
            timezone="Asia/Kolkata",
            currency="INR",
            opening_hours={"daily": "10:30 AM - 9:30 PM"},
            settings={"recycle_bin_retention_days": 30},
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings


@router.get("", response_model=ShopSettingsResponse)
def get_settings_endpoint(
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> ShopSettingsResponse:
    return ShopSettingsResponse.model_validate(_get_or_init_settings(db))


@router.patch("", response_model=ShopSettingsResponse)
def update_settings_endpoint(
    payload: ShopSettingsUpdate,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_owner),
) -> ShopSettingsResponse:
    settings = _get_or_init_settings(db)
    update_data = payload.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        setattr(settings, field, val)
    settings.updated_at = utc_now()
    AuditService(db).record(
        actor_id=current_user.id,
        entity_type="shop_settings",
        entity_id=settings.id,
        action="update",
        new_values=update_data,
    )
    db.commit()
    db.refresh(settings)
    return ShopSettingsResponse.model_validate(settings)
