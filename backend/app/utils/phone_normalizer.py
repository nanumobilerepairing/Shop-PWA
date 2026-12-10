import re
from typing import Optional


def normalize_phone(phone: Optional[str]) -> str:
    """
    Normalize a phone number to searchable digits.

    Strips formatting characters and normalizes common Indian prefixes (+91 / leading 0)
    when the remaining length is 10 digits.
    """
    if not phone:
        return ""
    digits = re.sub(r"\D+", "", phone.strip())
    if len(digits) == 13 and digits.startswith("910"):
        return digits[3:]
    if len(digits) == 12 and digits.startswith("91"):
        return digits[2:]
    if len(digits) == 11 and digits.startswith("0"):
        return digits[1:]
    return digits


def clean_phone_input(phone: Optional[str]) -> Optional[str]:
    """Validate and clean user-supplied phone input."""
    if phone is None:
        return None
    stripped = phone.strip()
    if not stripped:
        return None
    digits = normalize_phone(stripped)
    if len(digits) < 7 or len(digits) > 15:
        raise ValueError("Phone number must contain between 7 and 15 digits")
    return digits
