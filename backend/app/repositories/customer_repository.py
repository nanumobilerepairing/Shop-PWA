from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.utils.phone_normalizer import normalize_phone


class CustomerRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, customer_id: UUID, include_deleted: bool = False) -> Optional[Customer]:
        stmt = select(Customer).where(Customer.id == customer_id)
        if not include_deleted:
            stmt = stmt.where(Customer.deleted_at.is_(None))
        return self.db.execute(stmt).scalar_one_or_none()

    def search_and_list(
        self,
        search: Optional[str] = None,
        phone: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Customer], int]:
        stmt = select(Customer).where(Customer.deleted_at.is_(None))

        if phone:
            norm = normalize_phone(phone)
            if norm:
                stmt = stmt.where(
                    or_(
                        Customer.phone.ilike(f"%{norm}%"),
                        Customer.alternate_phone.ilike(f"%{norm}%"),
                    )
                )

        if search:
            term = search.strip()
            norm = normalize_phone(term)
            conditions = [Customer.full_name.ilike(f"%{term}%"), Customer.phone.ilike(f"%{term}%")]
            if norm:
                conditions.append(Customer.phone.ilike(f"%{norm}%"))
                conditions.append(Customer.alternate_phone.ilike(f"%{norm}%"))
            stmt = stmt.where(or_(*conditions))

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = self.db.execute(count_stmt).scalar_one()

        stmt = stmt.order_by(Customer.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
        items = list(self.db.execute(stmt).scalars().all())
        return items, total

    def create(self, customer: Customer) -> Customer:
        self.db.add(customer)
        self.db.flush()
        return customer
