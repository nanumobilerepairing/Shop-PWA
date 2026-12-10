from sqlalchemy import BigInteger, Integer, JSON
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base declarative class for all SQLAlchemy ORM models."""


# Cross-dialect helper types so PostgreSQL production DDL and SQLite test runs both work cleanly.
BigIntPKType = BigInteger().with_variant(Integer, "sqlite")
JSONBType = JSON().with_variant(JSONB, "postgresql")
