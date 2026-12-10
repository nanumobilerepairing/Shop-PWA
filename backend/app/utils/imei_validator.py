import re
from typing import Optional


def normalize_imei(imei: Optional[str]) -> Optional[str]:
    """Strip whitespace/hyphens from an IMEI string while preserving string representation."""
    if imei is None:
        return None
    cleaned = re.sub(r"[\s\-]+", "", imei.strip())
    return cleaned or None


def is_valid_imei_luhn(imei: str) -> bool:
    """Validate 15-digit IMEI using the Luhn checksum algorithm."""
    if not re.fullmatch(r"\d{15}", imei):
        return False
    total = 0
    for idx, ch in enumerate(imei):
        digit = int(ch)
        if idx % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0


def validate_imei_format(imei: Optional[str], strict_luhn: bool = False) -> Optional[str]:
    """Validate IMEI string (14-16 digits allowed unless strict Luhn is requested)."""
    cleaned = normalize_imei(imei)
    if cleaned is None:
        return None
    if not re.fullmatch(r"\d{14,16}", cleaned):
        raise ValueError("IMEI must be a 14 to 16 digit numeric string")
    if strict_luhn and len(cleaned) == 15 and not is_valid_imei_luhn(cleaned):
        raise ValueError("IMEI failed Luhn checksum validation")
    return cleaned


def mask_imei(imei: Optional[str]) -> Optional[str]:
    """Mask IMEI for list views so only the last 4 digits are visible."""
    cleaned = normalize_imei(imei)
    if not cleaned:
        return None
    if len(cleaned) <= 4:
        return "*" * len(cleaned)
    return "*" * (len(cleaned) - 4) + cleaned[-4:]
