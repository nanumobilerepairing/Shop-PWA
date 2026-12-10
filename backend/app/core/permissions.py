from enum import Enum
from typing import Iterable

from app.core.exceptions import PermissionDeniedError


class StaffRole(str, Enum):
    OWNER = "owner"
    EMPLOYEE = "employee"
    TECHNICIAN = "technician"


ALL_STAFF_ROLES = {StaffRole.OWNER.value, StaffRole.EMPLOYEE.value, StaffRole.TECHNICIAN.value}
AUTHORIZED_STAFF_ROLES = {StaffRole.OWNER.value, StaffRole.EMPLOYEE.value}
OWNER_ONLY_ROLES = {StaffRole.OWNER.value}


def ensure_role(user_role: str, allowed_roles: Iterable[str]) -> None:
    """Raise PermissionDeniedError if the staff role is not permitted."""
    normalized = (user_role or "").strip().lower()
    allowed = {r.strip().lower() for r in allowed_roles}
    if normalized not in allowed:
        raise PermissionDeniedError("Insufficient permissions for this operation")
