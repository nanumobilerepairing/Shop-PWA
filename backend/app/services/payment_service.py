from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Optional, Tuple
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.models.payment import Payment
from app.models.repair_job import RepairJob
from app.repositories.payment_repository import PaymentRepository
from app.repositories.repair_repository import RepairRepository
from app.schemas.payment import (
    PaymentCreate,
    PaymentRefundCreate,
    PaymentResponse,
    PaymentSummaryResponse,
)
from app.services.audit_service import AuditService
from app.utils.currency import compute_repair_financials, to_money
from app.utils.datetime_utils import to_ist, utc_now


class PaymentService:
    """Financial transaction ledger, balance calculation, and refund management."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = PaymentRepository(db)
        self.repair_repo = RepairRepository(db)
        self.audit = AuditService(db)

    @staticmethod
    def _to_response(payment: Payment) -> PaymentResponse:
        repair = payment.repair
        customer = repair.customer if repair else None
        return PaymentResponse(
            id=payment.id,
            repair_id=payment.repair_id,
            repair_reference=repair.repair_reference if repair else None,
            customer_name=customer.full_name if customer else None,
            amount=to_money(payment.amount),
            transaction_type=payment.transaction_type,
            payment_method=payment.payment_method,
            reference_number=payment.reference_number,
            idempotency_key=payment.idempotency_key,
            related_payment_id=payment.related_payment_id,
            notes=payment.notes,
            paid_at=payment.paid_at,
            created_by=payment.created_by,
            created_at=payment.created_at,
        )

    def list_payments(
        self,
        payment_method: Optional[str] = None,
        transaction_type: Optional[str] = None,
        paid_from: Optional[datetime] = None,
        paid_to: Optional[datetime] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[PaymentResponse], int]:
        items, total = self.repo.search_and_list(
            payment_method=payment_method,
            transaction_type=transaction_type,
            paid_from=paid_from,
            paid_to=paid_to,
            page=page,
            page_size=page_size,
        )
        return [self._to_response(p) for p in items], total

    def list_repair_payments(self, repair_id: UUID) -> List[PaymentResponse]:
        repair = self.repair_repo.get_by_id(repair_id)
        if not repair:
            raise NotFoundError("Repair job not found")
        payments = self.repo.list_for_repair(repair_id)
        return [
            PaymentResponse(
                id=p.id,
                repair_id=p.repair_id,
                repair_reference=repair.repair_reference,
                customer_name=repair.customer.full_name if repair.customer else None,
                amount=to_money(p.amount),
                transaction_type=p.transaction_type,
                payment_method=p.payment_method,
                reference_number=p.reference_number,
                idempotency_key=p.idempotency_key,
                related_payment_id=p.related_payment_id,
                notes=p.notes,
                paid_at=p.paid_at,
                created_by=p.created_by,
                created_at=p.created_at,
            )
            for p in payments
        ]

    def get_payment(self, payment_id: UUID) -> PaymentResponse:
        payment = self.repo.get_by_id(payment_id)
        if not payment:
            raise NotFoundError("Payment transaction not found")
        return self._to_response(payment)

    def record_payment(self, payload: PaymentCreate, actor_id: Optional[UUID] = None) -> PaymentResponse:
        if payload.idempotency_key and self.repo.get_by_idempotency_key(payload.idempotency_key):
            raise ConflictError("Duplicate payment submission prevented")

        repair = self.repair_repo.get_by_id(payload.repair_id)
        if not repair:
            raise NotFoundError("Repair job not found")

        payment = Payment(
            repair_id=repair.id,
            amount=to_money(payload.amount),
            transaction_type="receipt",
            payment_method=payload.payment_method.value,
            reference_number=payload.reference_number,
            idempotency_key=payload.idempotency_key,
            notes=payload.notes,
            paid_at=payload.paid_at or utc_now(),
            created_by=actor_id,
        )
        self.repo.create(payment)
        self.audit.record(
            actor_id=actor_id,
            entity_type="payment",
            entity_id=payment.id,
            action="create",
            new_values={
                "repair_id": str(repair.id),
                "amount": str(payment.amount),
                "transaction_type": "receipt",
                "payment_method": payment.payment_method,
            },
        )
        self.db.commit()
        created = self.repo.get_by_id(payment.id)
        return self._to_response(created)

    def refund_payment(
        self, payment_id: UUID, payload: PaymentRefundCreate, actor_id: Optional[UUID] = None
    ) -> PaymentResponse:
        if payload.idempotency_key and self.repo.get_by_idempotency_key(payload.idempotency_key):
            raise ConflictError("Duplicate refund submission prevented")

        original = self.repo.get_by_id(payment_id)
        if not original:
            raise NotFoundError("Original payment transaction not found")
        if original.transaction_type != "receipt":
            raise ValidationError("Refunds can only reference an original receipt transaction")

        repair = self.repair_repo.get_by_id(original.repair_id)
        if not repair:
            raise NotFoundError("Associated repair job not found")

        txs = [(p.transaction_type, p.amount) for p in repair.payments]
        fin = compute_repair_financials(repair.agreed_amount, repair.estimated_amount, txs)
        refund_amt = to_money(payload.amount)
        if refund_amt > fin["net_paid"]:
            raise ValidationError("Refund amount cannot exceed net paid receipts for this repair")

        refund = Payment(
            repair_id=repair.id,
            amount=refund_amt,
            transaction_type="refund",
            payment_method=payload.payment_method.value,
            reference_number=payload.reference_number,
            idempotency_key=payload.idempotency_key,
            related_payment_id=original.id,
            notes=payload.notes.strip(),
            paid_at=utc_now(),
            created_by=actor_id,
        )
        self.repo.create(refund)
        self.audit.record(
            actor_id=actor_id,
            entity_type="payment",
            entity_id=refund.id,
            action="refund",
            new_values={
                "related_payment_id": str(original.id),
                "amount": str(refund.amount),
                "reason": refund.notes,
            },
        )
        self.db.commit()
        created = self.repo.get_by_id(refund.id)
        return self._to_response(created)

    def get_summary(self) -> PaymentSummaryResponse:
        now_ist = to_ist(utc_now())
        today_date = now_ist.date()

        payments = self.db.execute(
            select(Payment).join(RepairJob, Payment.repair_id == RepairJob.id).where(RepairJob.deleted_at.is_(None))
        ).scalars().all()

        today_col = Decimal("0.00")
        month_col = Decimal("0.00")
        year_col = Decimal("0.00")
        total_refunds = Decimal("0.00")
        method_totals: Dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))

        for p in payments:
            p_ist = to_ist(p.paid_at)
            amt = to_money(p.amount)
            signed = amt if p.transaction_type == "receipt" else -amt
            if p.transaction_type == "refund":
                total_refunds += amt
            else:
                method_totals[p.payment_method] += amt

            if p_ist.year == now_ist.year:
                year_col += signed
                if p_ist.month == now_ist.month:
                    month_col += signed
                if p_ist.date() == today_date:
                    today_col += signed

        repairs = (
            self.db.execute(
                select(RepairJob)
                .options(joinedload(RepairJob.payments))
                .where(RepairJob.deleted_at.is_(None))
            )
            .unique()
            .scalars()
            .all()
        )
        outstanding = Decimal("0.00")
        for r in repairs:
            fin = compute_repair_financials(
                r.agreed_amount,
                r.estimated_amount,
                [(p.transaction_type, p.amount) for p in r.payments],
            )
            if fin["balance_due"] > Decimal("0.00"):
                outstanding += fin["balance_due"]

        return PaymentSummaryResponse(
            today_collections=to_money(today_col),
            monthly_collections=to_money(month_col),
            yearly_collections=to_money(year_col),
            total_refunds=to_money(total_refunds),
            total_outstanding_balance=to_money(outstanding),
            method_breakdown={k: to_money(v) for k, v in method_totals.items()},
        )
