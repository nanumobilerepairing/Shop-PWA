from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class BackupTriggerRequest(BaseModel):
    backup_type: str = "manual"


class BackupLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    backup_type: str
    storage_path: Optional[str] = None
    file_size: Optional[int] = None
    checksum: Optional[str] = None
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None


class BackupDownloadResponse(BaseModel):
    backup_id: UUID
    download_url: str
    expires_in_seconds: int
