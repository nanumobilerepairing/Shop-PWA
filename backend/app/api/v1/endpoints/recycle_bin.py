from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import require_authorized_staff, require_owner
from app.db.session import get_db
from app.schemas.auth import StaffProfileResponse
from app.schemas.report import RecycleBinItemResponse, RecycleBinRestoreRequest
from app.services.recycle_bin_service import RecycleBinService

router = APIRouter(prefix="/recycle-bin", tags=["Recycle Bin"])


@router.get("", response_model=List[RecycleBinItemResponse])
def list_deleted_records(
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(require_authorized_staff),
) -> List[RecycleBinItemResponse]:
    return RecycleBinService(db).list_deleted_items()


@router.post("/restore", status_code=status.HTTP_200_OK)
def restore_deleted_record(
    payload: RecycleBinRestoreRequest,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_authorized_staff),
):
    RecycleBinService(db).restore_item(payload.entity_type, payload.entity_id, actor_id=current_user.id)
    return {"status": "restored", "entity_type": payload.entity_type, "entity_id": str(payload.entity_id)}


@router.delete("/{entity_type}/{entity_id}", status_code=status.HTTP_204_NO_CONTENT)
def permanent_delete_record(
    entity_type: str,
    entity_id: UUID,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_owner),
) -> None:
    RecycleBinService(db).permanent_delete(entity_type, entity_id, actor_id=current_user.id)
