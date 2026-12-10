from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.exceptions import ValidationError
from app.models.device import Device
from app.models.mobile_model import MobileModel
from app.models.payment import Payment
from app.models.repair_job import RepairJob
from app.models.repair_service import RepairService
from app.models.shop_settings import ShopSettings
from app.schemas.report import (
    BrandAnalyticsRow,
    CollectionReportResponse,
    CollectionReportRow,
    RepairReportResponse,
    ServiceAnalyticsRow,
)
from app.services.repair_service import RepairJobService
from app.utils.csv_generator import generate_csv_bytes
from app.utils.currency import compute_repair_financials, format_inr, to_money
from app.utils.datetime_utils import format_ist, ist_day_bounds_utc, to_ist, utc_now
from app.utils.excel_generator import generate_excel_bytes
from app.utils.pdf_generator import generate_pdf_bytes


class ReportService:
    """Financial, operational, and exportable business reports."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def _get_shop_branding(self) -> Tuple[str, str, str]:
        settings = self.db.execute(select(ShopSettings)).scalar_one_or_none()
        if not settings:
            return (
                "Nanu Mobile Repairing",
                "98/A, Charari, Lal Bangla, J K Puri, Kanpur, Uttar Pradesh 208007",
                "088080 90800",
            )
        return (
            settings.shop_name,
            settings.address or "",
            settings.phone or "",
        )

    def get_collections_report(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        granularity: str = "daily",
    ) -> CollectionReportResponse:
        stmt = select(Payment).join(RepairJob, Payment.repair_id == RepairJob.id).where(RepairJob.deleted_at.is_(None))
        if start_date:
            start_utc, _ = ist_day_bounds_utc(start_date)
            stmt = stmt.where(Payment.paid_at >= start_utc)
        if end_date:
            _, end_utc = ist_day_bounds_utc(end_date)
            stmt = stmt.where(Payment.paid_at <= end_utc)

        payments = self.db.execute(stmt.order_by(Payment.paid_at.asc())).scalars().all()

        total_receipts = Decimal("0.00")
        total_refunds = Decimal("0.00")
        method_totals: Dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
        buckets: Dict[str, Dict[str, Any]] = {}

        for p in payments:
            p_ist = to_ist(p.paid_at)
            if granularity == "monthly":
                key = p_ist.strftime("%Y-%m")
            elif granularity == "yearly":
                key = p_ist.strftime("%Y")
            else:
                key = p_ist.strftime("%Y-%m-%d")

            if key not in buckets:
                buckets[key] = {"receipts": Decimal("0.00"), "refunds": Decimal("0.00"), "count": 0}

            amt = to_money(p.amount)
            buckets[key]["count"] += 1
            if p.transaction_type == "receipt":
                total_receipts += amt
                buckets[key]["receipts"] += amt
                method_totals[p.payment_method] += amt
            else:
                total_refunds += amt
                buckets[key]["refunds"] += amt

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

        rows = [
            CollectionReportRow(
                period=k,
                receipts=to_money(v["receipts"]),
                refunds=to_money(v["refunds"]),
                net_collections=to_money(v["receipts"] - v["refunds"]),
                transaction_count=v["count"],
            )
            for k, v in sorted(buckets.items())
        ]

        return CollectionReportResponse(
            start_date=start_date,
            end_date=end_date,
            total_receipts=to_money(total_receipts),
            total_refunds=to_money(total_refunds),
            net_collections=to_money(total_receipts - total_refunds),
            total_outstanding_balance=to_money(outstanding),
            method_breakdown={k: to_money(v) for k, v in method_totals.items()},
            breakdown=rows,
        )

    def get_repairs_report(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> RepairReportResponse:
        stmt = select(RepairJob).where(RepairJob.deleted_at.is_(None))
        if start_date:
            start_utc, _ = ist_day_bounds_utc(start_date)
            stmt = stmt.where(RepairJob.received_at >= start_utc)
        if end_date:
            _, end_utc = ist_day_bounds_utc(end_date)
            stmt = stmt.where(RepairJob.received_at <= end_utc)

        repairs = self.db.execute(stmt).scalars().all()
        counts: Counter[str] = Counter(r.status for r in repairs)

        durations: List[float] = []
        for r in repairs:
            if r.completed_at and r.received_at:
                diff = (r.completed_at - r.received_at).total_seconds() / 3600.0
                if diff >= 0:
                    durations.append(diff)

        avg_hours = round(sum(durations) / len(durations), 2) if durations else None
        active_count = counts.get("in_progress", 0)

        return RepairReportResponse(
            total_received=len(repairs),
            active_count=active_count,
            completed_count=counts.get("completed", 0),
            delivered_count=0,
            cancelled_count=0,
            average_completion_hours=avg_hours,
            status_counts=dict(counts),
        )

    def get_brand_analytics(self) -> List[BrandAnalyticsRow]:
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
        brand_totals: Dict[int, Dict[str, Any]] = {}
        for r in repairs:
            if not (r.device and r.device.model and r.device.model.brand):
                continue
            model = r.device.model
            brand = model.brand
            if brand.id not in brand_totals:
                brand_totals[brand.id] = {
                    "brand_id": brand.id,
                    "brand_name": brand.brand_name,
                    "repair_count": 0,
                    "models": Counter(),
                }
            brand_totals[brand.id]["repair_count"] += 1
            brand_totals[brand.id]["models"][model.model_name] += 1

        rows = [
            BrandAnalyticsRow(
                brand_id=b["brand_id"],
                brand_name=b["brand_name"],
                repair_count=b["repair_count"],
                top_models=[{"model_name": m, "count": c} for m, c in b["models"].most_common(5)],
            )
            for b in brand_totals.values()
        ]
        rows.sort(key=lambda x: x.repair_count, reverse=True)
        return rows

    def get_service_analytics(self) -> List[ServiceAnalyticsRow]:
        services = (
            self.db.execute(
                select(RepairService)
                .join(RepairJob, RepairService.repair_id == RepairJob.id)
                .options(joinedload(RepairService.category))
                .where(RepairJob.deleted_at.is_(None))
            )
            .scalars()
            .all()
        )
        agg: Dict[int, Dict[str, Any]] = {}
        for s in services:
            cat = s.category
            if not cat:
                continue
            if cat.id not in agg:
                agg[cat.id] = {
                    "category_id": cat.id,
                    "service_name": cat.service_name,
                    "request_count": 0,
                    "total_billed": Decimal("0.00"),
                }
            agg[cat.id]["request_count"] += s.quantity
            agg[cat.id]["total_billed"] += to_money(s.unit_price) * s.quantity

        rows = [
            ServiceAnalyticsRow(
                category_id=v["category_id"],
                service_name=v["service_name"],
                request_count=v["request_count"],
                total_billed=to_money(v["total_billed"]),
            )
            for v in agg.values()
        ]
        rows.sort(key=lambda x: x.request_count, reverse=True)
        return rows

    def export_repairs_report(
        self,
        export_format: str,
        search: Optional[str] = None,
        status: Optional[str] = None,
        payment_status: Optional[str] = None,
        brand_id: Optional[int] = None,
        received_from: Optional[datetime] = None,
        received_to: Optional[datetime] = None,
    ) -> Tuple[bytes, str, str]:
        fmt = export_format.lower().strip()
        if fmt not in {"pdf", "excel", "xlsx", "csv"}:
            raise ValidationError("Export format must be one of: pdf, excel, csv")

        repair_svc = RepairJobService(self.db)
        repairs, _ = repair_svc.list_repairs(
            search=search,
            status=status,
            payment_status=payment_status,
            brand_id=brand_id,
            received_from=received_from,
            received_to=received_to,
            page=1,
            page_size=1000,
        )

        headers = [
            "Reference",
            "Customer",
            "Phone",
            "Brand",
            "Model",
            "Status",
            "Payment Status",
            "Agreed Amount",
            "Net Paid",
            "Balance Due",
            "Received At",
        ]
        rows = []
        total_agreed = Decimal("0.00")
        total_paid = Decimal("0.00")
        total_balance = Decimal("0.00")

        for r in repairs:
            agreed = r.agreed_amount if r.agreed_amount is not None else (r.estimated_amount or Decimal("0.00"))
            total_agreed += agreed
            total_paid += r.net_paid
            if r.balance_due > Decimal("0.00"):
                total_balance += r.balance_due
            rows.append(
                {
                    "Reference": r.repair_reference,
                    "Customer": r.customer_name,
                    "Phone": r.customer_phone,
                    "Brand": r.brand_name or "",
                    "Model": r.model_name or "",
                    "Status": r.status,
                    "Payment Status": r.payment_status,
                    "Agreed Amount": str(agreed),
                    "Net Paid": str(r.net_paid),
                    "Balance Due": str(r.balance_due),
                    "Received At": format_ist(r.received_at),
                }
            )

        shop_name, shop_address, shop_phone = self._get_shop_branding()
        generated_at = format_ist(utc_now())
        date_range = (
            f"{format_ist(received_from) if received_from else 'Start'} to "
            f"{format_ist(received_to) if received_to else 'Present'}"
        )
        summary_items = [
            ("Total Records", len(rows)),
            ("Total Agreed/Estimated", format_inr(total_agreed)),
            ("Total Net Collections", format_inr(total_paid)),
            ("Total Outstanding Balance", format_inr(total_balance)),
        ]

        if fmt == "csv":
            return generate_csv_bytes(headers, rows), "text/csv; charset=utf-8", "nanu-repairs-report.csv"
        if fmt in {"excel", "xlsx"}:
            content = generate_excel_bytes(
                title="Repair & Collections Report",
                shop_name=shop_name,
                generated_at=generated_at,
                date_range=date_range,
                summary_items=summary_items,
                headers=headers,
                rows=rows,
            )
            return (
                content,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                "nanu-repairs-report.xlsx",
            )

        content = generate_pdf_bytes(
            title="Repair & Collections Report",
            shop_name=shop_name,
            shop_address=shop_address,
            shop_phone=shop_phone,
            generated_at=generated_at,
            date_range=date_range,
            summary_items=summary_items,
            headers=headers,
            rows=rows,
        )
        return content, "application/pdf", "nanu-repairs-report.pdf"
