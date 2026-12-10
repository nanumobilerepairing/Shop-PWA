from datetime import datetime
from decimal import Decimal
from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.customer import Customer
from app.models.device import Device
from app.models.mobile_brand import MobileBrand
from app.models.mobile_model import MobileModel
from app.models.mobile_model_alias import MobileModelAlias
from app.models.repair_job import RepairJob
from app.models.repair_service import RepairService
from app.models.service_category import ServiceCategory
from app.models.status_history import RepairStatusHistory
from app.utils.imei_validator import normalize_imei
from app.utils.phone_normalizer import normalize_phone

SORT_FIELD_MAP = {
    "newest": lambda: RepairJob.received_at.desc(),
    "oldest": lambda: RepairJob.received_at.asc(),
    "customer_asc": lambda: Customer.full_name.asc(),
    "customer_desc": lambda: Customer.full_name.desc(),
    "brand_model": lambda: (MobileBrand.brand_name.asc(), MobileModel.model_name.asc()),
    "amount_desc": lambda: func.coalesce(RepairJob.agreed_amount, RepairJob.estimated_amount, 0).desc(),
    "amount_asc": lambda: func.coalesce(RepairJob.agreed_amount, RepairJob.estimated_amount, 0).asc(),
    "updated_at": lambda: RepairJob.updated_at.desc(),
}


class RepairRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, repair_id: UUID, include_deleted: bool = False) -> Optional[RepairJob]:
        stmt = (
            select(RepairJob)
            .options(
                joinedload(RepairJob.customer),
                joinedload(RepairJob.device).joinedload(Device.model).joinedload(MobileModel.brand),
                joinedload(RepairJob.services).joinedload(RepairService.category),
                joinedload(RepairJob.payments),
            )
            .where(RepairJob.id == repair_id)
        )
        if not include_deleted:
            stmt = stmt.where(RepairJob.deleted_at.is_(None))
        return self.db.execute(stmt).unique().scalar_one_or_none()

    def list_by_customer(self, customer_id: UUID) -> List[RepairJob]:
        stmt = (
            select(RepairJob)
            .options(
                joinedload(RepairJob.customer),
                joinedload(RepairJob.device).joinedload(Device.model).joinedload(MobileModel.brand),
                joinedload(RepairJob.services).joinedload(RepairService.category),
                joinedload(RepairJob.payments),
            )
            .where(RepairJob.customer_id == customer_id, RepairJob.deleted_at.is_(None))
            .order_by(RepairJob.received_at.desc())
        )
        return list(self.db.execute(stmt).unique().scalars().all())

    def get_status_history(self, repair_id: UUID) -> List[RepairStatusHistory]:
        stmt = (
            select(RepairStatusHistory)
            .where(RepairStatusHistory.repair_id == repair_id)
            .order_by(RepairStatusHistory.changed_at.asc())
        )
        return list(self.db.execute(stmt).scalars().all())

    def search_and_filter(
        self,
        search: Optional[str] = None,
        status: Optional[str] = None,
        active_only: bool = False,
        brand_id: Optional[int] = None,
        model_id: Optional[int] = None,
        category_id: Optional[int] = None,
        received_from: Optional[datetime] = None,
        received_to: Optional[datetime] = None,
        completed_from: Optional[datetime] = None,
        completed_to: Optional[datetime] = None,
        delivered_from: Optional[datetime] = None,
        delivered_to: Optional[datetime] = None,
        min_amount: Optional[Decimal] = None,
        max_amount: Optional[Decimal] = None,
        sort_by: str = "newest",
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[RepairJob], int]:
        stmt = (
            select(RepairJob)
            .join(Customer, RepairJob.customer_id == Customer.id)
            .join(Device, RepairJob.device_id == Device.id)
            .join(MobileModel, Device.model_id == MobileModel.id)
            .join(MobileBrand, MobileModel.brand_id == MobileBrand.id)
            .where(RepairJob.deleted_at.is_(None))
        )

        if active_only:
            stmt = stmt.where(RepairJob.status == "in_progress")
        if status:
            stmt = stmt.where(RepairJob.status == status)
        if brand_id is not None:
            stmt = stmt.where(MobileBrand.id == brand_id)
        if model_id is not None:
            stmt = stmt.where(MobileModel.id == model_id)
        if category_id is not None:
            stmt = stmt.where(
                RepairJob.id.in_(select(RepairService.repair_id).where(RepairService.category_id == category_id))
            )

        if received_from:
            stmt = stmt.where(RepairJob.received_at >= received_from)
        if received_to:
            stmt = stmt.where(RepairJob.received_at <= received_to)
        if completed_from:
            stmt = stmt.where(RepairJob.completed_at >= completed_from)
        if completed_to:
            stmt = stmt.where(RepairJob.completed_at <= completed_to)
        if delivered_from:
            stmt = stmt.where(RepairJob.delivered_at >= delivered_from)
        if delivered_to:
            stmt = stmt.where(RepairJob.delivered_at <= delivered_to)

        effective_amount = func.coalesce(RepairJob.agreed_amount, RepairJob.estimated_amount, 0)
        if min_amount is not None:
            stmt = stmt.where(effective_amount >= min_amount)
        if max_amount is not None:
            stmt = stmt.where(effective_amount <= max_amount)

        if search:
            term = search.strip()
            norm_phone = normalize_phone(term)
            norm_imei = normalize_imei(term)
            service_match = (
                select(RepairService.repair_id)
                .join(ServiceCategory, RepairService.category_id == ServiceCategory.id)
                .where(
                    or_(
                        ServiceCategory.service_name.ilike(f"%{term}%"),
                        RepairService.description.ilike(f"%{term}%"),
                    )
                )
            )
            alias_match = select(MobileModelAlias.model_id).where(
                or_(
                    MobileModelAlias.manufacturer_code.ilike(f"%{term}%"),
                    MobileModelAlias.device_code.ilike(f"%{term}%"),
                )
            )
            conditions = [
                RepairJob.repair_reference.ilike(f"%{term}%"),
                Customer.full_name.ilike(f"%{term}%"),
                Customer.phone.ilike(f"%{term}%"),
                MobileBrand.brand_name.ilike(f"%{term}%"),
                MobileModel.model_name.ilike(f"%{term}%"),
                MobileModel.id.in_(alias_match),
                RepairJob.id.in_(service_match),
            ]
            if norm_phone:
                conditions.append(Customer.phone.ilike(f"%{norm_phone}%"))
            if norm_imei:
                conditions.append(Device.imei_1.ilike(f"%{norm_imei}%"))
                conditions.append(Device.imei_2.ilike(f"%{norm_imei}%"))
            stmt = stmt.where(or_(*conditions))

        total = self.db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()

        sort_key = sort_by if sort_by in SORT_FIELD_MAP else "newest"
        order_expr = SORT_FIELD_MAP[sort_key]()
        if isinstance(order_expr, tuple):
            stmt = stmt.order_by(*order_expr)
        else:
            stmt = stmt.order_by(order_expr)

        stmt = (
            stmt.options(
                joinedload(RepairJob.customer),
                joinedload(RepairJob.device).joinedload(Device.model).joinedload(MobileModel.brand),
                joinedload(RepairJob.services).joinedload(RepairService.category),
                joinedload(RepairJob.payments),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        items = list(self.db.execute(stmt).unique().scalars().all())
        return items, total
