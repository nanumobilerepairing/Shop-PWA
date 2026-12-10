import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import select
from app.core.config import get_settings
from app.db.session import get_session_factory
from app.models.customer import Customer
from app.models.payment import Payment
from app.models.repair_job import RepairJob
from app.models.repair_service import RepairService
from app.models.status_history import RepairStatusHistory
from app.utils.datetime_utils import utc_now


def cleanup_expired_records() -> int:
    """Purge soft-deleted records past retention window when no financial ledger rows depend on them."""
    settings = get_settings()
    cutoff = utc_now() - timedelta(days=settings.RECYCLE_BIN_RETENTION_DAYS)
    purged = 0

    session_factory = get_session_factory()
    with session_factory() as db:
        expired_repairs = (
            db.execute(select(RepairJob).where(RepairJob.deleted_at.is_not(None), RepairJob.deleted_at < cutoff))
            .scalars()
            .all()
        )
        for repair in expired_repairs:
            has_payments = db.execute(select(Payment.id).where(Payment.repair_id == repair.id)).first()
            if has_payments:
                continue
            db.query(RepairService).filter(RepairService.repair_id == repair.id).delete()
            db.query(RepairStatusHistory).filter(RepairStatusHistory.repair_id == repair.id).delete()
            db.delete(repair)
            purged += 1

        expired_customers = (
            db.execute(select(Customer).where(Customer.deleted_at.is_not(None), Customer.deleted_at < cutoff))
            .scalars()
            .all()
        )
        for customer in expired_customers:
            has_repairs = db.execute(select(RepairJob.id).where(RepairJob.customer_id == customer.id)).first()
            if has_repairs:
                continue
            db.delete(customer)
            purged += 1

        db.commit()
    return purged


if __name__ == "__main__":
    count = cleanup_expired_records()
    print(f"Purged {count} expired soft-deleted records.")
