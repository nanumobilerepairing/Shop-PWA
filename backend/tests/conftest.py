import os
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Set test environment before importing app modules
TEST_JWT_SECRET = "test-super-secret-jwt-key-for-nanu-mobile-repairing-32chars"
os.environ["APP_ENV"] = "test"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SUPABASE_JWT_SECRET"] = TEST_JWT_SECRET
os.environ["SUPABASE_URL"] = ""
os.environ["BACKUP_ENCRYPTION_KEY"] = "test-backup-encryption-secret-key-2026"

from app.core.config import get_settings  # noqa: E402
from app.core.security import rate_limiter  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import get_db  # noqa: E402
from app.main import create_app  # noqa: E402
from app.models.mobile_brand import MobileBrand  # noqa: E402
from app.models.mobile_model import MobileModel  # noqa: E402
from app.models.profile import Profile  # noqa: E402
from app.models.service_category import ServiceCategory  # noqa: E402

get_settings.cache_clear()


def make_token(user_id: uuid.UUID, email: str = "staff@nanurepair.local") -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "email": email,
        "aud": "authenticated",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(hours=1)).timestamp()),
    }
    return jwt.encode(payload, TEST_JWT_SECRET, algorithm="HS256")


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def seeded_data(db_session):
    owner_id = uuid.UUID("11111111-1111-1111-1111-111111111111")
    employee_id = uuid.UUID("22222222-2222-2222-2222-222222222222")
    tech_id = uuid.UUID("33333333-3333-3333-3333-333333333333")
    inactive_id = uuid.UUID("44444444-4444-4444-4444-444444444444")

    db_session.add_all(
        [
            Profile(id=owner_id, full_name="Nanu Owner", role="owner", is_active=True),
            Profile(id=employee_id, full_name="Shop Employee", role="employee", is_active=True),
            Profile(id=tech_id, full_name="Repair Tech", role="technician", is_active=True),
            Profile(id=inactive_id, full_name="Former Staff", role="employee", is_active=False),
        ]
    )

    vivo = MobileBrand(brand_name="Vivo", normalized_name="vivo", is_active=True)
    samsung = MobileBrand(brand_name="Samsung", normalized_name="samsung", is_active=True)
    db_session.add_all([vivo, samsung])
    db_session.flush()

    vivo_v40 = MobileModel(
        brand_id=vivo.id, model_name="V40", normalized_name="v40", source_name="test", is_custom=False
    )
    vivo_v30 = MobileModel(
        brand_id=vivo.id, model_name="V30", normalized_name="v30", source_name="test", is_custom=False
    )
    s24 = MobileModel(
        brand_id=samsung.id, model_name="Galaxy S24", normalized_name="galaxy s24", source_name="test", is_custom=False
    )
    db_session.add_all([vivo_v40, vivo_v30, s24])

    cat_display = ServiceCategory(
        service_name="Display replacement",
        description="Screen assembly replacement",
        default_price=Decimal("2500.00"),
        is_active=True,
    )
    cat_battery = ServiceCategory(
        service_name="Battery replacement",
        description="Battery swap",
        default_price=Decimal("1200.00"),
        is_active=True,
    )
    db_session.add_all([cat_display, cat_battery])
    db_session.commit()

    return {
        "owner_id": owner_id,
        "employee_id": employee_id,
        "tech_id": tech_id,
        "inactive_id": inactive_id,
        "owner_token": make_token(owner_id, "owner@nanu.local"),
        "employee_token": make_token(employee_id, "emp@nanu.local"),
        "tech_token": make_token(tech_id, "tech@nanu.local"),
        "inactive_token": make_token(inactive_id, "inactive@nanu.local"),
        "vivo": vivo,
        "samsung": samsung,
        "vivo_v40": vivo_v40,
        "vivo_v30": vivo_v30,
        "s24": s24,
        "cat_display": cat_display,
        "cat_battery": cat_battery,
    }


@pytest.fixture()
def client(db_session, seeded_data):
    rate_limiter.clear()
    app = create_app()

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
