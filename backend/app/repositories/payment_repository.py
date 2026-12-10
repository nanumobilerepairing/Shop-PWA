from datetime import datetime
from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.payment import Payment
from app.models.repair_job import RepairJob


class PaymentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, payment_id: UUID) -> Optional[Payment]:
        stmt = (
            select(Payment)
            .options(joinedload(Payment.repair).joinedload(RepairJob.customer))
            .where(Payment.id == payment_id)
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_idempotency_key(self, key: str) -> Optional[Payment]:
        return self.db.execute(select(Payment).where(Payment.idempotency_key == key)).scalar_one_or_none()

    def list_for_repair(self, repair_id: UUID) -> List[Payment]:
        stmt = (
            select(Payment)
            .where(Payment.repair_id == repair_id)
            .order_by(Payment.paid_at.asc(), Payment.created_at.asc())
        )
        return list(self.db.execute(stmt).scalars().all())

    def search_and_list(
        self,
        payment_method: Optional[str] = None,
        transaction_type: Optional[str] = None,
        paid_from: Optional[datetime] = None,
        paid_to: Optional[datetime] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Payment], int]:
        stmt = select(Payment).join(RepairJob, Payment.repair_id == RepairJob.id).where(RepairJob.deleted_at.is_(None))
        if payment_method:
            stmt = stmt.where(Payment.payment_method == payment_method)
        if transaction_type:
            stmt = stmt.where(Payment.transaction_type == transaction_type)
        if paid_from:
            stmt = stmt.where(Payment.paid_at >= paid_from)
        if paid_to:
            stmt = stmt.where(Payment.paid_at <= paid_to)

        total = self.db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
        stmt = (
            stmt.options(joinedload(Payment.repair).joinedload(RepairJob.customer))
            .order_by(Payment.paid_at.desc(), Payment.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        items = list(self.db.execute(stmt).scalars().all())
        return items, total

    def create(self, payment: Payment) -> Payment:
        self.db.add(payment)
        self.db.flush()
        return payment
