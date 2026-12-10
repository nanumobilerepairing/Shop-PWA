from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import require_owner
from app.db.session import get_db
from app.schemas.auth import StaffProfileResponse
from app.schemas.backup import BackupDownloadResponse, BackupLogResponse, BackupTriggerRequest
from app.services.backup_service import BackupService

router = APIRouter(prefix="/backups", tags=["Backups"])


@router.get("", response_model=List[BackupLogResponse])
def list_backups(
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(require_owner),
) -> List[BackupLogResponse]:
    return BackupService(db).list_backups()


@router.post("", response_model=BackupLogResponse, status_code=status.HTTP_202_ACCEPTED)
def request_manual_backup(
    payload: BackupTriggerRequest = BackupTriggerRequest(),
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_owner),
) -> BackupLogResponse:
    return BackupService(db).trigger_manual_backup(backup_type=payload.backup_type, actor_id=current_user.id)


@router.get("/{backup_id}/download", response_model=BackupDownloadResponse)
def download_backup(
    backup_id: UUID,
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_owner),
) -> BackupDownloadResponse:
    return BackupService(db).get_download_url(backup_id, actor_id=current_user.id)
