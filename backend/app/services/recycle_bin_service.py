from datetime import timedelta, timezone
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.models.customer import Customer
from app.models.device import Device
from app.models.payment import Payment
from app.models.repair_job import RepairJob
from app.models.repair_service import RepairService
from app.models.status_history import RepairStatusHistory
from app.schemas.report import RecycleBinItemResponse
from app.services.audit_service import AuditService
from app.utils.datetime_utils import utc_now


class RecycleBinService:
    """Soft-deletion inspection, retention enforcement, restoration, and owner-controlled purge."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()
        self.audit = AuditService(db)

    def _ensure_aware(self, dt):
        if dt.tzinfo is None:
            return dt.replace(tzinfo=timezone.utc)
        return dt

    def list_deleted_items(self) -> List[RecycleBinItemResponse]:
        retention = timedelta(days=self.settings.RECYCLE_BIN_RETENTION_DAYS)
        items: List[RecycleBinItemResponse] = []

        repairs = self.db.execute(select(RepairJob).where(RepairJob.deleted_at.is_not(None))).scalars().all()
        for r in repairs:
            del_at = self._ensure_aware(r.deleted_at)
            items.append(
                RecycleBinItemResponse(
                    entity_type="repair_job",
                    entity_id=r.id,
                    display_label=r.repair_reference,
                    deleted_at=del_at,
                    expires_at=del_at + retention,
                )
            )

        customers = self.db.execute(select(Customer).where(Customer.deleted_at.is_not(None))).scalars().all()
        for c in customers:
            del_at = self._ensure_aware(c.deleted_at)
            items.append(
                RecycleBinItemResponse(
                    entity_type="customer",
                    entity_id=c.id,
                    display_label=f"{c.full_name} ({c.phone})",
                    deleted_at=del_at,
                    expires_at=del_at + retention,
                )
            )

        devices = self.db.execute(select(Device).where(Device.deleted_at.is_not(None))).scalars().all()
        for d in devices:
            del_at = self._ensure_aware(d.deleted_at)
            items.append(
                RecycleBinItemResponse(
                    entity_type="device",
                    entity_id=d.id,
                    display_label=f"Device {d.imei_1 or str(d.id)[:8]}",
                    deleted_at=del_at,
                    expires_at=del_at + retention,
                )
            )

        items.sort(key=lambda i: i.deleted_at, reverse=True)
        return items

    def restore_item(self, entity_type: str, entity_id: UUID, actor_id: Optional[UUID] = None) -> None:
        retention = timedelta(days=self.settings.RECYCLE_BIN_RETENTION_DAYS)
        now = utc_now()

        model_map = {
            "repair_job": RepairJob,
            "customer": Customer,
            "device": Device,
        }
        model_cls = model_map.get(entity_type)
        if not model_cls:
            raise ValidationError(f"Unsupported entity type '{entity_type}'")

        record = self.db.execute(select(model_cls).where(model_cls.id == entity_id)).scalar_one_or_none()
        if not record or record.deleted_at is None:
            raise NotFoundError("Deleted record not found in recycle bin")

        deleted_at = self._ensure_aware(record.deleted_at)
        if now > deleted_at + retention:
            raise ValidationError("Record retention period has expired and it can no longer be restored")

        record.deleted_at = None
        record.updated_at = now
        self.audit.record(
            actor_id=actor_id,
            entity_type=entity_type,
            entity_id=entity_id,
            action="restore",
            old_values={"deleted_at": deleted_at.isoformat()},
            new_values={"deleted_at": None},
        )
        self.db.commit()

    def permanent_delete(self, entity_type: str, entity_id: UUID, actor_id: Optional[UUID] = None) -> None:
        """
        Owner-only permanent deletion of soft-deleted records.

        Refuses deletion if financial ledger rows (payments) are attached, preserving financial integrity.
        """
        if entity_type == "repair_job":
            repair = self.db.execute(select(RepairJob).where(RepairJob.id == entity_id)).scalar_one_or_none()
            if not repair or repair.deleted_at is None:
                raise NotFoundError("Soft-deleted repair not found")
            has_payments = self.db.execute(select(Payment.id).where(Payment.repair_id == repair.id)).first()
            if has_payments:
                raise ConflictError("Cannot permanently delete repair with financial ledger transactions")
            self.db.query(RepairService).filter(RepairService.repair_id == repair.id).delete()
            self.db.query(RepairStatusHistory).filter(RepairStatusHistory.repair_id == repair.id).delete()
            self.db.delete(repair)
        elif entity_type == "customer":
            customer = self.db.execute(select(Customer).where(Customer.id == entity_id)).scalar_one_or_none()
            if not customer or customer.deleted_at is None:
                raise NotFoundError("Soft-deleted customer not found")
            has_repairs = self.db.execute(select(RepairJob.id).where(RepairJob.customer_id == customer.id)).first()
            if has_repairs:
                raise ConflictError("Cannot permanently delete customer with linked repair history")
            self.db.delete(customer)
        else:
            raise ValidationError(f"Unsupported permanent deletion entity '{entity_type}'")

        self.audit.record(
            actor_id=actor_id,
            entity_type=entity_type,
            entity_id=entity_id,
            action="permanent_delete",
        )
        self.db.commit()
