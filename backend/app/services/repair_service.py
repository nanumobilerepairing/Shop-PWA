from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Optional, Set, Tuple
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.models.customer import Customer
from app.models.device import Device
from app.models.payment import Payment
from app.models.repair_job import RepairJob
from app.models.repair_service import RepairService as RepairServiceModel
from app.models.service_category import ServiceCategory
from app.models.shop_settings import ShopSettings
from app.models.status_history import RepairStatusHistory
from app.repositories.catalogue_repository import CatalogueRepository
from app.repositories.customer_repository import CustomerRepository
from app.repositories.device_repository import DeviceRepository
from app.repositories.payment_repository import PaymentRepository
from app.repositories.repair_repository import RepairRepository
from app.schemas.repair import (
    RepairCreate,
    RepairResponse,
    RepairServiceItemResponse,
    RepairStatus,
    RepairStatusHistoryResponse,
    RepairStatusUpdate,
    RepairUpdate,
)
from app.services.audit_service import AuditService
from app.utils.currency import compute_repair_financials, to_money
from app.utils.datetime_utils import format_ist, to_ist, utc_now
from app.utils.imei_validator import mask_imei
from app.utils.pdf_generator import generate_repair_bill_pdf
from app.utils.reference_generator import generate_repair_reference

ALLOWED_STATUS_TRANSITIONS: Dict[str, Set[str]] = {
    RepairStatus.IN_PROGRESS.value: {
        RepairStatus.COMPLETED.value,
    },
    RepairStatus.COMPLETED.value: set(),
}


class RepairJobService:
    """Core repair job transactions, status lifecycle, search, and restoration."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = RepairRepository(db)
        self.customer_repo = CustomerRepository(db)
        self.device_repo = DeviceRepository(db)
        self.catalogue_repo = CatalogueRepository(db)
        self.payment_repo = PaymentRepository(db)
        self.audit = AuditService(db)

    def _to_response(self, repair: RepairJob, duplicate_warning: Optional[str] = None) -> RepairResponse:
        device = repair.device
        model = device.model if device else None
        brand = model.brand if model else None
        txs = [(p.transaction_type, p.amount) for p in repair.payments]
        fin = compute_repair_financials(repair.agreed_amount, repair.estimated_amount, txs)

        service_items = [
            RepairServiceItemResponse(
                id=s.id,
                category_id=s.category_id,
                category_name=s.category.service_name if s.category else None,
                description=s.description,
                quantity=s.quantity,
                unit_price=to_money(s.unit_price),
            )
            for s in repair.services
        ]

        return RepairResponse(
            id=repair.id,
            repair_reference=repair.repair_reference,
            customer_id=repair.customer_id,
            customer_name=repair.customer.full_name if repair.customer else "",
            customer_phone=repair.customer.phone if repair.customer else "",
            device_id=repair.device_id,
            brand_id=brand.id if brand else None,
            brand_name=brand.brand_name if brand else None,
            model_id=model.id if model else None,
            model_name=model.model_name if model else None,
            imei_1=device.imei_1 if device else None,
            masked_imei_1=mask_imei(device.imei_1) if device else None,
            device_colour=device.colour if device else None,
            status=repair.status,
            estimated_amount=to_money(repair.estimated_amount) if repair.estimated_amount is not None else None,
            agreed_amount=to_money(repair.agreed_amount) if repair.agreed_amount is not None else None,
            total_receipts=fin["total_receipts"],
            total_refunds=fin["total_refunds"],
            net_paid=fin["net_paid"],
            balance_due=fin["balance_due"],
            payment_status=fin["payment_status"],
            received_at=repair.received_at,
            completed_at=repair.completed_at,
            delivered_at=repair.delivered_at,
            version=repair.version,
            created_at=repair.created_at,
            updated_at=repair.updated_at,
            services=service_items,
            duplicate_device_warning=duplicate_warning,
        )

    def create_repair(self, payload: RepairCreate, actor_id: Optional[UUID] = None) -> RepairResponse:
        if payload.advance_payment and payload.advance_payment.idempotency_key:
            if self.payment_repo.get_by_idempotency_key(payload.advance_payment.idempotency_key):
                raise ConflictError("Duplicate advance payment submission detected")

        # Resolve or create customer
        if payload.customer_id:
            customer = self.customer_repo.get_by_id(payload.customer_id)
            if not customer:
                raise NotFoundError("Selected customer not found")
        elif payload.customer:
            customer = Customer(
                full_name=payload.customer.full_name.strip(),
                phone=payload.customer.phone,
                alternate_phone=payload.customer.alternate_phone,
                address=payload.customer.address,
                notes=payload.customer.notes,
            )
            self.customer_repo.create(customer)
        else:
            raise ValidationError("Either customer_id or customer details must be provided")

        # Check duplicate active repair warning for IMEI if provided
        duplicate_warning: Optional[str] = None
        if payload.device_id:
            device = self.device_repo.get_by_id(payload.device_id)
            if not device:
                raise NotFoundError("Selected device not found")
            if device.customer_id != customer.id:
                raise ValidationError("Selected device does not belong to the selected customer")
            active_refs = self.device_repo.find_active_repair_refs_for_devices([device.id])
            if active_refs:
                duplicate_warning = f"Active repair already exists for this device ({', '.join(active_refs)})"
        elif payload.device:
            model = self.catalogue_repo.get_model_by_id(payload.device.model_id)
            if not model:
                raise NotFoundError("Selected mobile model not found")
            for imei in (payload.device.imei_1, payload.device.imei_2):
                if imei:
                    existing_devices = self.device_repo.find_by_imei(imei)
                    if existing_devices:
                        refs = self.device_repo.find_active_repair_refs_for_devices([d.id for d in existing_devices])
                        if refs:
                            duplicate_warning = f"Active repair already exists for IMEI {imei} ({', '.join(refs)})"
                            break
            device = Device(
                customer_id=customer.id,
                model_id=payload.device.model_id,
                imei_1=payload.device.imei_1,
                imei_2=payload.device.imei_2,
                colour=payload.device.colour,
            )
            self.device_repo.create(device)
        else:
            raise ValidationError("Either device_id or device details must be provided")

        # Validate service categories
        category_ids = {s.category_id for s in payload.services}
        existing_cats = self.db.execute(
            select(ServiceCategory.id).where(ServiceCategory.id.in_(category_ids))
        ).scalars().all()
        if len(set(existing_cats)) != len(category_ids):
            raise NotFoundError("One or more service categories do not exist")

        repair_ref = generate_repair_reference(self.db)
        received_ts = payload.received_at or utc_now()

        repair = RepairJob(
            repair_reference=repair_ref,
            customer_id=customer.id,
            device_id=device.id,
            status=RepairStatus.IN_PROGRESS.value,
            estimated_amount=to_money(payload.estimated_amount) if payload.estimated_amount is not None else None,
            agreed_amount=to_money(payload.agreed_amount) if payload.agreed_amount is not None else None,
            received_at=received_ts,
            created_by=actor_id,
        )
        self.db.add(repair)
        self.db.flush()

        for svc in payload.services:
            self.db.add(
                RepairServiceModel(
                    repair_id=repair.id,
                    category_id=svc.category_id,
                    description=svc.description,
                    quantity=svc.quantity,
                    unit_price=to_money(svc.unit_price),
                )
            )

        self.db.add(
            RepairStatusHistory(
                repair_id=repair.id,
                old_status=None,
                new_status=RepairStatus.IN_PROGRESS.value,
                notes="Repair job created",
                changed_by=actor_id,
                changed_at=received_ts,
            )
        )

        if payload.advance_payment:
            adv = payload.advance_payment
            self.payment_repo.create(
                Payment(
                    repair_id=repair.id,
                    amount=to_money(adv.amount),
                    transaction_type="receipt",
                    payment_method=adv.payment_method,
                    reference_number=adv.reference_number,
                    idempotency_key=adv.idempotency_key,
                    notes=adv.notes or "Advance payment",
                    paid_at=utc_now(),
                    created_by=actor_id,
                )
            )

        self.audit.record(
            actor_id=actor_id,
            entity_type="repair_job",
            entity_id=repair.id,
            action="create",
            new_values={
                "repair_reference": repair.repair_reference,
                "customer_id": str(repair.customer_id),
                "device_id": str(repair.device_id),
                "status": repair.status,
            },
        )
        self.db.commit()
        created = self.repo.get_by_id(repair.id)
        return self._to_response(created, duplicate_warning=duplicate_warning)

    def get_repair(self, repair_id: UUID) -> RepairResponse:
        repair = self.repo.get_by_id(repair_id)
        if not repair:
            raise NotFoundError("Repair job not found")
        return self._to_response(repair)

    def list_repairs(
        self,
        search: Optional[str] = None,
        status: Optional[str] = None,
        active_only: bool = False,
        brand_id: Optional[int] = None,
        model_id: Optional[int] = None,
        category_id: Optional[int] = None,
        payment_status: Optional[str] = None,
        payment_method: Optional[str] = None,
        received_from: Optional[datetime] = None,
        received_to: Optional[datetime] = None,
        completed_from: Optional[datetime] = None,
        completed_to: Optional[datetime] = None,
        delivered_from: Optional[datetime] = None,
        delivered_to: Optional[datetime] = None,
        min_amount: Optional[Decimal] = None,
        max_amount: Optional[Decimal] = None,
        min_balance: Optional[Decimal] = None,
        max_balance: Optional[Decimal] = None,
        sort_by: str = "newest",
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[RepairResponse], int]:
        needs_post_filter = any(
            x is not None for x in (payment_status, payment_method, min_balance, max_balance)
        ) or sort_by in {"balance_desc", "balance_asc"}

        fetch_page = 1 if needs_post_filter else page
        fetch_size = 1000 if needs_post_filter else page_size

        repairs, total = self.repo.search_and_filter(
            search=search,
            status=status,
            active_only=active_only,
            brand_id=brand_id,
            model_id=model_id,
            category_id=category_id,
            received_from=received_from,
            received_to=received_to,
            completed_from=completed_from,
            completed_to=completed_to,
            delivered_from=delivered_from,
            delivered_to=delivered_to,
            min_amount=min_amount,
            max_amount=max_amount,
            sort_by=sort_by,
            page=fetch_page,
            page_size=fetch_size,
        )

        responses = [self._to_response(r) for r in repairs]

        if needs_post_filter:
            filtered: List[RepairResponse] = []
            for item, raw in zip(responses, repairs):
                if payment_status and item.payment_status != payment_status:
                    continue
                if payment_method and not any(p.payment_method == payment_method for p in raw.payments):
                    continue
                if min_balance is not None and item.balance_due < min_balance:
                    continue
                if max_balance is not None and item.balance_due > max_balance:
                    continue
                filtered.append(item)

            if sort_by == "balance_desc":
                filtered.sort(key=lambda r: r.balance_due, reverse=True)
            elif sort_by == "balance_asc":
                filtered.sort(key=lambda r: r.balance_due)

            total = len(filtered)
            start = (page - 1) * page_size
            return filtered[start : start + page_size], total

        return responses, total

    def list_customer_repairs(self, customer_id: UUID) -> List[RepairResponse]:
        if not self.customer_repo.get_by_id(customer_id):
            raise NotFoundError("Customer not found")
        return [self._to_response(r) for r in self.repo.list_by_customer(customer_id)]

    def update_repair(self, repair_id: UUID, payload: RepairUpdate, actor_id: Optional[UUID] = None) -> RepairResponse:
        repair = self.repo.get_by_id(repair_id)
        if not repair:
            raise NotFoundError("Repair job not found")

        if payload.expected_version is not None and repair.version != payload.expected_version:
            raise ConflictError(
                "Repair record was modified by another session. Refresh before saving.",
                details={"current_version": repair.version, "expected_version": payload.expected_version},
            )

        update_data = payload.model_dump(exclude_unset=True, exclude={"expected_version", "services"})
        old_values = {
            "estimated_amount": str(repair.estimated_amount) if repair.estimated_amount is not None else None,
            "agreed_amount": str(repair.agreed_amount) if repair.agreed_amount is not None else None,
        }

        for field, value in update_data.items():
            if field in {"estimated_amount", "agreed_amount"} and value is not None:
                setattr(repair, field, to_money(value))
            else:
                setattr(repair, field, value)

        if payload.services is not None:
            if not payload.services:
                raise ValidationError("Repair must retain at least one service")
            category_ids = {s.category_id for s in payload.services}
            existing_cats = self.db.execute(
                select(ServiceCategory.id).where(ServiceCategory.id.in_(category_ids))
            ).scalars().all()
            if len(set(existing_cats)) != len(category_ids):
                raise NotFoundError("One or more service categories do not exist")

            for existing_svc in list(repair.services):
                self.db.delete(existing_svc)
            self.db.flush()

            for svc in payload.services:
                self.db.add(
                    RepairServiceModel(
                        repair_id=repair.id,
                        category_id=svc.category_id,
                        description=svc.description,
                        quantity=svc.quantity,
                        unit_price=to_money(svc.unit_price),
                    )
                )

        repair.version += 1
        repair.updated_at = utc_now()

        self.audit.record(
            actor_id=actor_id,
            entity_type="repair_job",
            entity_id=repair.id,
            action="update",
            old_values=old_values,
            new_values={k: str(v) if isinstance(v, Decimal) else v for k, v in update_data.items()},
        )
        self.db.commit()
        updated = self.repo.get_by_id(repair.id)
        return self._to_response(updated)

    def change_status(
        self, repair_id: UUID, payload: RepairStatusUpdate, actor_id: Optional[UUID] = None
    ) -> RepairResponse:
        repair = self.repo.get_by_id(repair_id)
        if not repair:
            raise NotFoundError("Repair job not found")

        if payload.expected_version is not None and repair.version != payload.expected_version:
            raise ConflictError("Repair status conflict detected. Refresh before retrying.")

        old_status = repair.status
        new_status = payload.new_status.value
        if old_status == new_status:
            raise ValidationError(f"Repair is already in '{new_status}' status")

        allowed = ALLOWED_STATUS_TRANSITIONS.get(old_status, set())
        if new_status not in allowed:
            raise ValidationError(f"Invalid status transition from '{old_status}' to '{new_status}'")

        now = utc_now()
        repair.status = new_status
        if new_status == RepairStatus.COMPLETED.value and repair.completed_at is None:
            repair.completed_at = now
        repair.version += 1
        repair.updated_at = now

        self.db.add(
            RepairStatusHistory(
                repair_id=repair.id,
                old_status=old_status,
                new_status=new_status,
                notes=payload.notes,
                changed_by=actor_id,
                changed_at=now,
            )
        )
        self.audit.record(
            actor_id=actor_id,
            entity_type="repair_job",
            entity_id=repair.id,
            action="status_change",
            old_values={"status": old_status},
            new_values={"status": new_status, "notes": payload.notes},
        )
        self.db.commit()
        updated = self.repo.get_by_id(repair.id)
        return self._to_response(updated)

    def get_status_history(self, repair_id: UUID) -> List[RepairStatusHistoryResponse]:
        if not self.repo.get_by_id(repair_id, include_deleted=True):
            raise NotFoundError("Repair job not found")
        return [RepairStatusHistoryResponse.model_validate(h) for h in self.repo.get_status_history(repair_id)]

    def soft_delete_repair(self, repair_id: UUID, actor_id: Optional[UUID] = None) -> None:
        repair = self.repo.get_by_id(repair_id)
        if not repair:
            raise NotFoundError("Repair job not found")
        repair.deleted_at = utc_now()
        repair.version += 1
        self.audit.record(
            actor_id=actor_id,
            entity_type="repair_job",
            entity_id=repair.id,
            action="delete",
            old_values={"deleted_at": None},
            new_values={"deleted_at": repair.deleted_at.isoformat()},
        )
        self.db.commit()

    def restore_repair(self, repair_id: UUID, actor_id: Optional[UUID] = None) -> RepairResponse:
        repair = self.repo.get_by_id(repair_id, include_deleted=True)
        if not repair:
            raise NotFoundError("Repair job not found")
        if repair.deleted_at is None:
            raise ValidationError("Repair job is not deleted")

        old_deleted = repair.deleted_at.isoformat()
        repair.deleted_at = None
        repair.updated_at = utc_now()
        repair.version += 1
        self.audit.record(
            actor_id=actor_id,
            entity_type="repair_job",
            entity_id=repair.id,
            action="restore",
            old_values={"deleted_at": old_deleted},
            new_values={"deleted_at": None},
        )
        self.db.commit()
        restored = self.repo.get_by_id(repair.id)
        return self._to_response(restored)

    def export_bill_pdf(self, repair_id: UUID) -> Tuple[bytes, str]:
        """Generate a printable customer bill PDF and suggested filename for a repair job."""
        repair = self.repo.get_by_id(repair_id)
        if not repair or repair.deleted_at is not None:
            raise NotFoundError("Repair job not found")

        settings = self.db.execute(select(ShopSettings)).scalar_one_or_none()
        shop_name = (settings.shop_name if settings and settings.shop_name else "Nanu Mobile Repairing")
        shop_address = (
            settings.address
            if settings and settings.address
            else "98/A, Charari, Lal Bangla, J K Puri, Kanpur, Uttar Pradesh 208007"
        )
        shop_phone = settings.phone if settings and settings.phone else "088080 90800"
        shop_email = settings.email if settings and settings.email else "nanumobilerepairing@gmail.com"
        shop_instagram = "@nanu_mobile_repairing"

        device = repair.device
        model = device.model if device else None
        brand = model.brand if model else None
        customer = repair.customer

        txs = [(p.transaction_type, p.amount) for p in repair.payments]
        fin = compute_repair_financials(repair.agreed_amount, repair.estimated_amount, txs)

        def _fmt_bill_dt(dt: Optional[datetime]) -> str:
            ist_dt = to_ist(dt)
            if ist_dt is None:
                return ""
            return ist_dt.strftime("%d %b %Y, %I:%M %p IST")

        services_payload = [
            {
                "name": s.category.service_name if s.category else (s.description or "Repair Service"),
                "description": s.description,
                "quantity": s.quantity,
                "unit_price": to_money(s.unit_price),
            }
            for s in repair.services
        ]

        payments_payload = [
            {
                "date": _fmt_bill_dt(p.paid_at).replace(" IST", ""),
                "payment_method": p.payment_method,
                "transaction_type": p.transaction_type,
                "amount": to_money(p.amount),
            }
            for p in sorted(repair.payments, key=lambda item: item.paid_at or repair.received_at)
        ]

        pdf_bytes = generate_repair_bill_pdf(
            shop_name=shop_name,
            shop_address=shop_address,
            shop_phone=shop_phone,
            shop_email=shop_email,
            shop_instagram=shop_instagram,
            repair_reference=repair.repair_reference,
            received_at=_fmt_bill_dt(repair.received_at),
            completed_at=_fmt_bill_dt(repair.completed_at) if repair.completed_at else None,
            repair_status=repair.status,
            customer_name=customer.full_name if customer else "",
            customer_phone=customer.phone if customer else "",
            customer_alternate_phone=customer.alternate_phone if customer else None,
            customer_address=customer.address if customer else None,
            brand_name=brand.brand_name if brand else None,
            model_name=model.model_name if model else None,
            imei_1=device.imei_1 if device else None,
            device_colour=device.colour if device else None,
            services=services_payload,
            estimated_amount=repair.estimated_amount,
            total_amount=fin["target_amount"],
            net_paid=fin["net_paid"],
            total_refunds=fin["total_refunds"],
            balance_due=fin["balance_due"],
            payment_status=fin["payment_status"],
            payments=payments_payload,
            generated_at=format_ist(utc_now()),
        )
        safe_ref = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in repair.repair_reference)
        return pdf_bytes, f"Nanu_Bill_{safe_ref}.pdf"
