from typing import Any, Optional


class AppException(Exception):
    """Base application exception with safe HTTP error mapping."""

    def __init__(
        self,
        message: str,
        status_code: int = 400,
        error_code: str = "BAD_REQUEST",
        details: Optional[Any] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details


class AuthenticationError(AppException):
    def __init__(self, message: str = "Authentication required") -> None:
        super().__init__(message=message, status_code=401, error_code="UNAUTHORIZED")


class PermissionDeniedError(AppException):
    def __init__(self, message: str = "Insufficient permissions for this operation") -> None:
        super().__init__(message=message, status_code=403, error_code="FORBIDDEN")


class NotFoundError(AppException):
    def __init__(self, message: str = "Requested resource was not found") -> None:
        super().__init__(message=message, status_code=404, error_code="NOT_FOUND")


class ConflictError(AppException):
    def __init__(self, message: str = "Duplicate or conflicting operation", details: Optional[Any] = None) -> None:
        super().__init__(message=message, status_code=409, error_code="CONFLICT", details=details)


class ValidationError(AppException):
    def __init__(self, message: str = "Validation failed", details: Optional[Any] = None) -> None:
        super().__init__(message=message, status_code=422, error_code="VALIDATION_ERROR", details=details)


class RateLimitError(AppException):
    def __init__(self, message: str = "Too many requests. Please try again shortly.") -> None:
        super().__init__(message=message, status_code=429, error_code="RATE_LIMITED")


class ServiceUnavailableError(AppException):
    def __init__(self, message: str = "Service temporarily unavailable") -> None:
        super().__init__(message=message, status_code=503, error_code="SERVICE_UNAVAILABLE")
