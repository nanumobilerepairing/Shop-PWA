import base64
import gzip
import hashlib
import json
from typing import Any, Dict, List, Optional
from uuid import UUID

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import NotFoundError, ServiceUnavailableError, ValidationError
from app.integrations.external_backup import ExternalBackupAdapter
from app.integrations.supabase_storage import SupabaseStorageClient
from app.models.backup_log import BackupLog
from app.models.customer import Customer
from app.models.device import Device
from app.models.mobile_brand import MobileBrand
from app.models.mobile_model import MobileModel
from app.models.payment import Payment
from app.models.repair_job import RepairJob
from app.models.repair_service import RepairService
from app.models.service_category import ServiceCategory
from app.models.shop_settings import ShopSettings
from app.schemas.backup import BackupDownloadResponse, BackupLogResponse
from app.services.audit_service import AuditService
from app.utils.datetime_utils import utc_now


def derive_fernet_key(secret: str) -> bytes:
    """Derive a valid 32-byte urlsafe base64 Fernet key from configured secret."""
    try:
        raw = base64.urlsafe_b64decode(secret.encode("utf-8"))
        if len(raw) == 32:
            return secret.encode("utf-8")
    except Exception:
        pass
    digest = hashlib.sha256(secret.encode("utf-8")).digest()
    return base64.urlsafe_b64encode(digest)


def encrypt_backup_payload(raw_bytes: bytes, encryption_key: str) -> tuple[bytes, str]:
    """Compress, encrypt using authenticated Fernet (AES-CBC + HMAC-SHA256), and checksum."""
    if not encryption_key:
        raise ValidationError("BACKUP_ENCRYPTION_KEY is required for encrypted backups")
    compressed = gzip.compress(raw_bytes)
    fernet = Fernet(derive_fernet_key(encryption_key))
    encrypted = fernet.encrypt(compressed)
    checksum = hashlib.sha256(encrypted).hexdigest()
    return encrypted, checksum


def decrypt_and_verify_backup(encrypted_bytes: bytes, expected_checksum: str, encryption_key: str) -> bytes:
    """Verify SHA-256 checksum and decrypt authenticated backup payload."""
    actual_checksum = hashlib.sha256(encrypted_bytes).hexdigest()
    if actual_checksum != expected_checksum:
        raise ValidationError("Backup checksum verification failed (corrupted backup)")
    try:
        fernet = Fernet(derive_fernet_key(encryption_key))
        compressed = fernet.decrypt(encrypted_bytes)
        return gzip.decompress(compressed)
    except (InvalidToken, OSError) as exc:
        raise ValidationError("Backup decryption failed (corrupted or invalid key)") from exc


class BackupService:
    """Encrypted cloud backup metadata, manual backup trigger, and signed download URLs."""

    def __init__(
        self,
        db: Session,
        storage_client: Optional[SupabaseStorageClient] = None,
        external_adapter: Optional[ExternalBackupAdapter] = None,
    ) -> None:
        self.db = db
        self.settings = get_settings()
        self.storage = storage_client or SupabaseStorageClient(self.settings)
        self.external = external_adapter or ExternalBackupAdapter()
        self.audit = AuditService(db)

    def list_backups(self, limit: int = 50) -> List[BackupLogResponse]:
        logs = self.db.execute(select(BackupLog).order_by(BackupLog.started_at.desc()).limit(limit)).scalars().all()
        return [BackupLogResponse.model_validate(b) for b in logs]

    def _export_logical_snapshot_json(self) -> bytes:
        def serialize_rows(model_cls) -> List[Dict[str, Any]]:
            rows = self.db.execute(select(model_cls)).scalars().all()
            out = []
            for row in rows:
                d = {}
                for col in row.__table__.columns:
                    val = getattr(row, col.name)
                    d[col.name] = str(val) if val is not None else None
                out.append(d)
            return out

        snapshot = {
            "exported_at": utc_now().isoformat(),
            "tables": {
                "shop_settings": serialize_rows(ShopSettings),
                "service_categories": serialize_rows(ServiceCategory),
                "mobile_brands": serialize_rows(MobileBrand),
                "mobile_models": serialize_rows(MobileModel),
                "customers": serialize_rows(Customer),
                "devices": serialize_rows(Device),
                "repair_jobs": serialize_rows(RepairJob),
                "repair_services": serialize_rows(RepairService),
                "payments": serialize_rows(Payment),
            },
        }
        return json.dumps(snapshot, indent=2).encode("utf-8")

    def trigger_manual_backup(self, backup_type: str = "manual", actor_id: Optional[UUID] = None) -> BackupLogResponse:
        if backup_type not in {"daily", "weekly", "monthly", "manual"}:
            raise ValidationError("backup_type must be daily, weekly, monthly, or manual")

        log = BackupLog(backup_type=backup_type, status="running", started_at=utc_now())
        self.db.add(log)
        self.db.flush()

        enc_key = self.settings.BACKUP_ENCRYPTION_KEY
        if not enc_key:
            log.status = "failed"
            log.completed_at = utc_now()
            log.error_message = "Backup encryption key is not configured"
            self.db.commit()
            raise ServiceUnavailableError("Backup encryption key is not configured")

        try:
            raw_snapshot = self._export_logical_snapshot_json()
            encrypted_bytes, checksum = encrypt_backup_payload(raw_snapshot, enc_key)
            storage_path = f"{backup_type}/backup-{log.id}.json.gz.enc"
            self.storage.upload_bytes(storage_path, encrypted_bytes)
            self.external.upload_encrypted_copy(f"backup-{log.id}.json.gz.enc", encrypted_bytes, checksum)

            log.storage_path = storage_path
            log.file_size = len(encrypted_bytes)
            log.checksum = checksum
            log.status = "success"
            log.completed_at = utc_now()
        except Exception as exc:
            log.status = "failed"
            log.completed_at = utc_now()
            log.error_message = str(exc)[:300]
            self.db.commit()
            if isinstance(exc, ServiceUnavailableError):
                raise
            raise ServiceUnavailableError("Backup operation failed; check backup logs for details") from exc

        self.audit.record(
            actor_id=actor_id,
            entity_type="backup",
            entity_id=log.id,
            action="create",
            new_values={"backup_type": backup_type, "status": "success", "checksum": log.checksum},
        )
        self.db.commit()
        self.db.refresh(log)
        return BackupLogResponse.model_validate(log)

    def get_download_url(self, backup_id: UUID, actor_id: Optional[UUID] = None) -> BackupDownloadResponse:
        log = self.db.execute(select(BackupLog).where(BackupLog.id == backup_id)).scalar_one_or_none()
        if not log or log.status != "success" or not log.storage_path:
            raise NotFoundError("Successful backup record not found")

        expires_in = 300
        signed_url = self.storage.create_signed_download_url(log.storage_path, expires_in=expires_in)
        self.audit.record(
            actor_id=actor_id,
            entity_type="backup",
            entity_id=log.id,
            action="download",
        )
        self.db.commit()
        return BackupDownloadResponse(backup_id=log.id, download_url=signed_url, expires_in_seconds=expires_in)
