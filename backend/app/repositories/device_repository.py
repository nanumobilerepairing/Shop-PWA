from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.device import Device
from app.models.mobile_model import MobileModel
from app.models.repair_job import RepairJob
from app.utils.imei_validator import normalize_imei

TERMINAL_REPAIR_STATUSES = {"completed"}


class DeviceRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, device_id: UUID, include_deleted: bool = False) -> Optional[Device]:
        stmt = (
            select(Device)
            .options(joinedload(Device.model).joinedload(MobileModel.brand), joinedload(Device.customer))
            .where(Device.id == device_id)
        )
        if not include_deleted:
            stmt = stmt.where(Device.deleted_at.is_(None))
        return self.db.execute(stmt).scalar_one_or_none()

    def list_by_customer(self, customer_id: UUID) -> List[Device]:
        stmt = (
            select(Device)
            .options(joinedload(Device.model).joinedload(MobileModel.brand))
            .where(Device.customer_id == customer_id, Device.deleted_at.is_(None))
            .order_by(Device.created_at.desc())
        )
        return list(self.db.execute(stmt).scalars().all())

    def search_and_list(
        self,
        search: Optional[str] = None,
        customer_id: Optional[UUID] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Device], int]:
        stmt = select(Device).where(Device.deleted_at.is_(None))
        if customer_id:
            stmt = stmt.where(Device.customer_id == customer_id)
        if search:
            term = search.strip()
            norm_imei = normalize_imei(term) or term
            stmt = stmt.where(
                or_(
                    Device.imei_1.ilike(f"%{norm_imei}%"),
                    Device.imei_2.ilike(f"%{norm_imei}%"),
                    Device.colour.ilike(f"%{term}%"),
                )
            )

        total = self.db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
        stmt = (
            stmt.options(joinedload(Device.model).joinedload(MobileModel.brand))
            .order_by(Device.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        items = list(self.db.execute(stmt).scalars().all())
        return items, total

    def find_by_imei(self, imei: str) -> List[Device]:
        cleaned = normalize_imei(imei)
        if not cleaned:
            return []
        stmt = (
            select(Device)
            .options(joinedload(Device.model).joinedload(MobileModel.brand))
            .where(
                Device.deleted_at.is_(None),
                or_(Device.imei_1 == cleaned, Device.imei_2 == cleaned),
            )
        )
        return list(self.db.execute(stmt).scalars().all())

    def find_active_repair_refs_for_devices(self, device_ids: List[UUID]) -> List[str]:
        if not device_ids:
            return []
        stmt = select(RepairJob.repair_reference).where(
            RepairJob.device_id.in_(device_ids),
            RepairJob.deleted_at.is_(None),
            RepairJob.status.notin_(TERMINAL_REPAIR_STATUSES),
        )
        return list(self.db.execute(stmt).scalars().all())

    def create(self, device: Device) -> Device:
        self.db.add(device)
        self.db.flush()
        return device
