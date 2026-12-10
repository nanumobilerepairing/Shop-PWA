from decimal import Decimal

import pytest

from app.core.config import Settings
from app.core.exceptions import ValidationError
from app.services.backup_service import decrypt_and_verify_backup, encrypt_backup_payload
from app.utils.currency import compute_repair_financials, to_money
from app.utils.imei_validator import mask_imei, validate_imei_format
from app.utils.phone_normalizer import clean_phone_input, normalize_phone


def test_financial_calculations_example_from_prd():
    # PRD Section 11.4: Total 2500, Advance 500, Second 1000 => Net paid 1500, Balance 1000
    fin = compute_repair_financials(
        agreed_amount=Decimal("2500.00"),
        estimated_amount=Decimal("2500.00"),
        transactions=[
            ("receipt", Decimal("500.00")),
            ("receipt", Decimal("1000.00")),
        ],
    )
    assert fin["net_paid"] == Decimal("1500.00")
    assert fin["balance_due"] == Decimal("1000.00")
    assert fin["payment_status"] == "partially_paid"


def test_financial_overpayment_and_refund():
    fin = compute_repair_financials(
        agreed_amount=Decimal("1000.00"),
        estimated_amount=None,
        transactions=[
            ("receipt", Decimal("1200.00")),
        ],
    )
    assert fin["balance_due"] == Decimal("-200.00")
    assert fin["payment_status"] == "overpaid"

    after_refund = compute_repair_financials(
        agreed_amount=Decimal("1000.00"),
        estimated_amount=None,
        transactions=[
            ("receipt", Decimal("1200.00")),
            ("refund", Decimal("200.00")),
        ],
    )
    assert after_refund["net_paid"] == Decimal("1000.00")
    assert after_refund["balance_due"] == Decimal("0.00")
    assert after_refund["payment_status"] == "paid"


def test_to_money_avoids_float_drift():
    assert to_money("199.995") == Decimal("200.00")
    assert to_money(0.1 + 0.2) == Decimal("0.30")


def test_imei_validation_and_masking():
    assert validate_imei_format("356938035643809", strict_luhn=True) == "356938035643809"
    assert mask_imei("356938035643809") == "***********3809"
    with pytest.raises(ValueError):
        validate_imei_format("12345")


def test_phone_normalization():
    assert normalize_phone("+91 088080 90800") == "8808090800"
    assert normalize_phone("+91 98765-43210") == "9876543210"
    assert clean_phone_input("088080 90800") == "8808090800"


def test_backup_encryption_and_corruption_rejection():
    raw = b'{"tables":{"customers":[]}}'
    key = "test-backup-encryption-secret-key-2026"
    encrypted, checksum = encrypt_backup_payload(raw, key)
    assert encrypted != raw

    decrypted = decrypt_and_verify_backup(encrypted, checksum, key)
    assert decrypted == raw

    # TC-15: Corrupted backup rejected
    corrupted = encrypted[:-4] + b"XXXX"
    with pytest.raises(ValidationError):
        decrypt_and_verify_backup(corrupted, checksum, key)


def test_sqlalchemy_database_url_normalization():
    s1 = Settings(DATABASE_URL="postgres://user:pass@db.supabase.co:5432/postgres?sslmode=require")
    s2 = Settings(DATABASE_URL="postgresql://user:pass@db.supabase.co:5432/postgres?sslmode=require")
    s3 = Settings(DATABASE_URL="postgresql+psycopg://user:pass@db.supabase.co:5432/postgres")
    assert s1.sqlalchemy_database_url.startswith("postgresql+psycopg://")
    assert s2.sqlalchemy_database_url.startswith("postgresql+psycopg://")
    assert s3.sqlalchemy_database_url == "postgresql+psycopg://user:pass@db.supabase.co:5432/postgres"
