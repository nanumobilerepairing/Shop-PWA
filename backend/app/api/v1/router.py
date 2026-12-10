from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.v1.endpoints import (
    audit_logs,
    auth,
    backups,
    brands,
    catalogue,
    customers,
    dashboard,
    devices,
    models,
    payments,
    recycle_bin,
    repairs,
    reports,
    services,
    settings,
)
from app.db.session import get_db

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(customers.router)
api_router.include_router(brands.router)
api_router.include_router(models.router)
api_router.include_router(catalogue.router)
api_router.include_router(devices.router)
api_router.include_router(repairs.router)
api_router.include_router(services.router)
api_router.include_router(payments.router)
api_router.include_router(reports.router)
api_router.include_router(recycle_bin.router)
api_router.include_router(audit_logs.router)
api_router.include_router(backups.router)
api_router.include_router(settings.router)


@api_router.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    """Service and database connectivity health check."""
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
