from collections import Counter
from datetime import timedelta
from decimal import Decimal
from typing import Any, Dict

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.device import Device
from app.models.mobile_model import MobileModel
from app.models.payment import Payment
from app.models.repair_job import RepairJob
from app.schemas.report import DashboardSummaryResponse
from app.services.payment_service import PaymentService
from app.services.repair_service import RepairJobService
from app.utils.currency import compute_repair_financials, to_money
from app.utils.datetime_utils import to_ist, utc_now


class DashboardService:
    """Dashboard operational cards, recent activity, and charts."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_summary(self) -> DashboardSummaryResponse:
        now_ist = to_ist(utc_now())
        today_date = now_ist.date()

        repairs = (
            self.db.execute(
                select(RepairJob).options(joinedload(RepairJob.payments)).where(RepairJob.deleted_at.is_(None))
            )
            .unique()
            .scalars()
            .all()
        )

        today_new = 0
        total_active = 0
        pending = 0
        in_progress = 0
        completed = 0
        ready_for_delivery = 0
        outstanding = Decimal("0.00")

        for r in repairs:
            rec_ist = to_ist(r.received_at)
            if rec_ist and rec_ist.date() == today_date:
                today_new += 1

            if r.status == "in_progress":
                total_active += 1
                in_progress += 1
            elif r.status == "completed":
                completed += 1

            fin = compute_repair_financials(
                r.agreed_amount,
                r.estimated_amount,
                [(p.transaction_type, p.amount) for p in r.payments],
            )
            if fin["balance_due"] > Decimal("0.00"):
                outstanding += fin["balance_due"]

        payments = self.db.execute(
            select(Payment).join(RepairJob, Payment.repair_id == RepairJob.id).where(RepairJob.deleted_at.is_(None))
        ).scalars().all()
        today_collections = Decimal("0.00")
        for p in payments:
            p_ist = to_ist(p.paid_at)
            if p_ist and p_ist.date() == today_date:
                amt = to_money(p.amount)
                today_collections += amt if p.transaction_type == "receipt" else -amt

        return DashboardSummaryResponse(
            today_new_repairs=today_new,
            total_active_repairs=total_active,
            pending_repairs=pending,
            in_progress_repairs=in_progress,
            completed_repairs=completed,
            ready_for_delivery=ready_for_delivery,
            today_collections=to_money(today_collections),
            total_outstanding_balance=to_money(outstanding),
        )

    def get_recent_activity(self, limit: int = 8) -> Dict[str, Any]:
        repair_svc = RepairJobService(self.db)
        payment_svc = PaymentService(self.db)
        recent_repairs, _ = repair_svc.list_repairs(sort_by="newest", page=1, page_size=limit)
        recent_payments, _ = payment_svc.list_payments(page=1, page_size=limit)
        return {
            "recent_repairs": recent_repairs,
            "recent_payments": recent_payments,
        }

    def get_charts(self, days: int = 14) -> Dict[str, Any]:
        now_ist = to_ist(utc_now())
        start_date = now_ist.date() - timedelta(days=days - 1)

        daily_map: Dict[str, Decimal] = {
            (start_date + timedelta(days=i)).isoformat(): Decimal("0.00") for i in range(days)
        }
        payments = self.db.execute(
            select(Payment).join(RepairJob, Payment.repair_id == RepairJob.id).where(RepairJob.deleted_at.is_(None))
        ).scalars().all()

        for p in payments:
            p_date = to_ist(p.paid_at).date().isoformat()
            if p_date in daily_map:
                amt = to_money(p.amount)
                daily_map[p_date] += amt if p.transaction_type == "receipt" else -amt

        repairs = (
            self.db.execute(
                select(RepairJob)
                .options(joinedload(RepairJob.device).joinedload(Device.model).joinedload(MobileModel.brand))
                .where(RepairJob.deleted_at.is_(None))
            )
            .unique()
            .scalars()
            .all()
        )
        status_counts: Counter[str] = Counter()
        brand_counts: Counter[str] = Counter()

        for r in repairs:
            status_counts[r.status] += 1
            if r.device and r.device.model and r.device.model.brand:
                brand_counts[r.device.model.brand.brand_name] += 1

        return {
            "collection_trend": [{"date": d, "amount": to_money(v)} for d, v in sorted(daily_map.items())],
            "status_distribution": [{"status": k, "count": v} for k, v in status_counts.items()],
            "top_brands": [{"brand_name": k, "count": v} for k, v in brand_counts.most_common(8)],
        }
