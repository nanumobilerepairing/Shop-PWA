from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.logging import sanitize_dict
from app.models.audit_log import AuditLog
from app.repositories.audit_repository import AuditRepository


class AuditService:
    """Service for recording and querying sanitized audit trail entries."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = AuditRepository(db)

    def record(
        self,
        actor_id: Optional[UUID],
        entity_type: str,
        entity_id: Any,
        action: str,
        old_values: Optional[Dict[str, Any]] = None,
        new_values: Optional[Dict[str, Any]] = None,
    ) -> AuditLog:
        sanitized_old = sanitize_dict(old_values) if old_values is not None else None
        sanitized_new = sanitize_dict(new_values) if new_values is not None else None
        entry = AuditLog(
            actor_id=actor_id,
            entity_type=entity_type,
            entity_id=str(entity_id),
            action=action,
            old_values=sanitized_old,
            new_values=sanitized_new,
        )
        return self.repo.create(entry)

    def list_logs(
        self,
        entity_type: Optional[str] = None,
        action: Optional[str] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[AuditLog], int]:
        return self.repo.list_logs(
            entity_type=entity_type,
            action=action,
            date_from=date_from,
            date_to=date_to,
            page=page,
            page_size=page_size,
        )
