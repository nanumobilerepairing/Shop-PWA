import calendar
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.exceptions import NotFoundError
from app.models.customer import Customer
from app.models.repair_job import RepairJob
from app.repositories.customer_repository import CustomerRepository
from app.schemas.customer import CustomerCreate, CustomerResponse, CustomerUpdate
from app.services.audit_service import AuditService
from app.utils.currency import compute_repair_financials
from app.utils.datetime_utils import format_ist, to_ist, utc_now
from app.utils.pdf_generator import generate_customer_directory_pdf


class CustomerService:
    """Customer lifecycle, search, and balance aggregation."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = CustomerRepository(db)
        self.audit = AuditService(db)

    def _to_response(self, customer: Customer) -> CustomerResponse:
        repairs = self.db.execute(
            select(RepairJob)
            .options(joinedload(RepairJob.payments))
            .where(RepairJob.customer_id == customer.id, RepairJob.deleted_at.is_(None))
        ).unique().scalars().all()

        outstanding = Decimal("0.00")
        for repair in repairs:
            txs = [(p.transaction_type, p.amount) for p in repair.payments]
            fin = compute_repair_financials(repair.agreed_amount, repair.estimated_amount, txs)
            if fin["balance_due"] > Decimal("0.00"):
                outstanding += fin["balance_due"]

        return CustomerResponse(
            id=customer.id,
            full_name=customer.full_name,
            phone=customer.phone,
            alternate_phone=customer.alternate_phone,
            address=customer.address,
            notes=customer.notes,
            created_at=customer.created_at,
            updated_at=customer.updated_at,
            repair_count=len(repairs),
            outstanding_balance=outstanding.quantize(Decimal("0.01")),
        )

    def list_customers(
        self,
        search: Optional[str] = None,
        phone: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[CustomerResponse], int]:
        customers, total = self.repo.search_and_list(search=search, phone=phone, page=page, page_size=page_size)
        return [self._to_response(c) for c in customers], total

    def get_customer(self, customer_id: UUID) -> CustomerResponse:
        customer = self.repo.get_by_id(customer_id)
        if not customer:
            raise NotFoundError("Customer not found")
        return self._to_response(customer)

    def create_customer(self, payload: CustomerCreate, actor_id: Optional[UUID] = None) -> CustomerResponse:
        customer = Customer(
            full_name=payload.full_name,
            phone=payload.phone,
            alternate_phone=payload.alternate_phone,
            address=payload.address,
            notes=payload.notes,
        )
        self.repo.create(customer)
        self.audit.record(
            actor_id=actor_id,
            entity_type="customer",
            entity_id=customer.id,
            action="create",
            new_values={"full_name": customer.full_name, "phone": customer.phone},
        )
        self.db.commit()
        self.db.refresh(customer)
        return self._to_response(customer)

    def update_customer(
        self, customer_id: UUID, payload: CustomerUpdate, actor_id: Optional[UUID] = None
    ) -> CustomerResponse:
        customer = self.repo.get_by_id(customer_id)
        if not customer:
            raise NotFoundError("Customer not found")

        old_values = {
            "full_name": customer.full_name,
            "phone": customer.phone,
            "alternate_phone": customer.alternate_phone,
            "address": customer.address,
        }
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(customer, field, value)
        customer.updated_at = utc_now()

        self.audit.record(
            actor_id=actor_id,
            entity_type="customer",
            entity_id=customer.id,
            action="update",
            old_values=old_values,
            new_values=update_data,
        )
        self.db.commit()
        self.db.refresh(customer)
        return self._to_response(customer)

    def soft_delete_customer(self, customer_id: UUID, actor_id: Optional[UUID] = None) -> None:
        customer = self.repo.get_by_id(customer_id)
        if not customer:
            raise NotFoundError("Customer not found")
        customer.deleted_at = utc_now()
        self.audit.record(
            actor_id=actor_id,
            entity_type="customer",
            entity_id=customer.id,
            action="delete",
            old_values={"deleted_at": None},
            new_values={"deleted_at": customer.deleted_at.isoformat()},
        )
        self.db.commit()

    def export_customers_pdf(
        self,
        month: Optional[int] = None,
        year: Optional[int] = None,
        search: Optional[str] = None,
    ) -> Tuple[bytes, str]:
        now_ist = to_ist(utc_now())
        if month is not None and year is None:
            year = now_ist.year

        if year is not None and month is not None:
            month_name = calendar.month_name[month]
            period_label = f"{month_name} {year}"
            filename = f"nanu-customers-{month_name.lower()}-{year}.pdf"
        elif year is not None:
            period_label = f"Year {year}"
            filename = f"nanu-customers-{year}.pdf"
        else:
            period_label = "All Time"
            filename = "nanu-customers-all.pdf"

        customers, _ = self.repo.search_and_list(search=search, page=1, page_size=5000)
        cust_ids = [c.id for c in customers]
        visits_by_customer: Dict[UUID, List[datetime]] = defaultdict(list)

        if cust_ids:
            repair_rows = self.db.execute(
                select(RepairJob.customer_id, RepairJob.received_at).where(
                    RepairJob.customer_id.in_(cust_ids),
                    RepairJob.deleted_at.is_(None),
                )
            ).all()
            for cid, rec_at in repair_rows:
                if rec_at is not None:
                    visits_by_customer[cid].append(rec_at)

        def matches_period(dt: Optional[datetime]) -> bool:
            if year is None:
                return True
            ist_dt = to_ist(dt)
            if ist_dt is None or ist_dt.year != year:
                return False
            if month is not None and ist_dt.month != month:
                return False
            return True

        filtered_entries: List[Tuple[datetime, Dict[str, Any]]] = []
        for c in customers:
            all_visits = sorted(visits_by_customer.get(c.id, []))
            if year is not None:
                if all_visits:
                    matching_visits = [dt for dt in all_visits if matches_period(dt)]
                    if not matching_visits:
                        continue
                    display_last_dt = max(matching_visits)
                else:
                    if not matches_period(c.created_at):
                        continue
                    display_last_dt = None
            else:
                display_last_dt = max(all_visits) if all_visits else None

            last_ist = to_ist(display_last_dt) if display_last_dt else None
            sort_key = display_last_dt or c.created_at
            filtered_entries.append(
                (
                    sort_key,
                    {
                        "full_name": c.full_name,
                        "phone": c.phone,
                        "alternate_phone": c.alternate_phone,
                        "address": c.address or "—",
                        "services_count": len(all_visits),
                        "last_visited": last_ist.strftime("%d %b %Y") if last_ist else "—",
                    },
                )
            )

        filtered_entries.sort(key=lambda item: item[0], reverse=True)
        rows = [entry[1] for entry in filtered_entries]

        pdf_bytes = generate_customer_directory_pdf(
            shop_name="Nanu Mobile Repairing",
            shop_address="98/A, Charari, Lal Bangla, J K Puri, Kanpur, Uttar Pradesh 208007",
            shop_phone="088080 90800",
            shop_email="nanumobilerepairing@gmail.com",
            period_label=period_label,
            generated_at=format_ist(utc_now()),
            rows=rows,
        )
        return pdf_bytes, filename
