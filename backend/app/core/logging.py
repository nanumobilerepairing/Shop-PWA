import logging
import re
from typing import Any, Dict

SENSITIVE_KEYS = {
    "password",
    "token",
    "access_token",
    "refresh_token",
    "secret",
    "authorization",
    "service_role_key",
    "supabase_service_role_key",
    "backup_encryption_key",
    "database_url",
    "api_key",
}

BEARER_RE = re.compile(r"(Bearer\s+)[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE)
DSN_PASSWORD_RE = re.compile(r"(postgresql(?:\+\w+)?://[^:]+:)[^@]+(@)", re.IGNORECASE)


def redact_sensitive_string(value: str) -> str:
    """Redact credentials, bearer tokens, and database passwords from log text."""
    sanitized = BEARER_RE.sub(r"\1[REDACTED]", value)
    sanitized = DSN_PASSWORD_RE.sub(r"\1[REDACTED]\2", sanitized)
    return sanitized


def sanitize_dict(data: Any) -> Any:
    """Recursively redact sensitive dictionary fields before logging or auditing."""
    if isinstance(data, dict):
        cleaned: Dict[str, Any] = {}
        for key, val in data.items():
            if str(key).lower() in SENSITIVE_KEYS:
                cleaned[key] = "[REDACTED]"
            else:
                cleaned[key] = sanitize_dict(val)
        return cleaned
    if isinstance(data, list):
        return [sanitize_dict(item) for item in data]
    if isinstance(data, str):
        return redact_sensitive_string(data)
    return data


class RedactingFilter(logging.Filter):
    """Logging filter that strips sensitive values from log messages."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = redact_sensitive_string(record.msg)
        if record.args:
            if isinstance(record.args, tuple):
                record.args = tuple(
                    redact_sensitive_string(arg) if isinstance(arg, str) else arg for arg in record.args
                )
            elif isinstance(record.args, dict):
                record.args = sanitize_dict(record.args)
        return True


def configure_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure structured application logging with sensitive data redaction."""
    root_logger = logging.getLogger("nanu_backend")
    if not root_logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%SZ",
        )
        handler.setFormatter(formatter)
        handler.addFilter(RedactingFilter())
        root_logger.addHandler(handler)
    root_logger.setLevel(level)
    return root_logger
