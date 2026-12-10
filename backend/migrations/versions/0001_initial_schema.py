"""Initial schema for Nanu Mobile Repairing v2.0

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-09
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "profiles",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("full_name", sa.String(length=150), nullable=False),
        sa.Column("role", sa.String(length=30), nullable=False, server_default="employee"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "customers",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("full_name", sa.String(length=150), nullable=False),
        sa.Column("phone", sa.String(length=30), nullable=False),
        sa.Column("alternate_phone", sa.String(length=30), nullable=True),
        sa.Column("address", sa.Text(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_customers_phone", "customers", ["phone"])
    op.create_index("idx_customers_full_name", "customers", ["full_name"])
    op.create_index("idx_customers_deleted_at", "customers", ["deleted_at"])

    op.create_table(
        "mobile_brands",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("brand_name", sa.String(length=100), nullable=False),
        sa.Column("normalized_name", sa.String(length=100), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("normalized_name"),
    )

    op.create_table(
        "mobile_models",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("brand_id", sa.BigInteger(), nullable=False),
        sa.Column("model_name", sa.String(length=200), nullable=False),
        sa.Column("normalized_name", sa.String(length=200), nullable=False),
        sa.Column("release_year", sa.Integer(), nullable=True),
        sa.Column("source_name", sa.String(length=100), nullable=True),
        sa.Column("source_url", sa.Text(), nullable=True),
        sa.Column("is_custom", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["brand_id"], ["mobile_brands.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("brand_id", "normalized_name", name="uq_mobile_models_brand_norm"),
    )
    op.create_index("idx_models_brand", "mobile_models", ["brand_id"])
    op.create_index("idx_models_name", "mobile_models", ["normalized_name"])

    op.create_table(
        "mobile_model_aliases",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("model_id", sa.BigInteger(), nullable=False),
        sa.Column("manufacturer_code", sa.String(length=150), nullable=True),
        sa.Column("device_code", sa.String(length=150), nullable=True),
        sa.Column("region", sa.String(length=100), nullable=True),
        sa.ForeignKeyConstraint(["model_id"], ["mobile_models.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_model_aliases_model_id", "mobile_model_aliases", ["model_id"])
    op.create_index("idx_model_aliases_manufacturer_code", "mobile_model_aliases", ["manufacturer_code"])

    op.create_table(
        "devices",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("customer_id", sa.Uuid(), nullable=False),
        sa.Column("model_id", sa.BigInteger(), nullable=False),
        sa.Column("imei_1", sa.String(length=30), nullable=True),
        sa.Column("imei_2", sa.String(length=30), nullable=True),
        sa.Column("colour", sa.String(length=60), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["customer_id"], ["customers.id"]),
        sa.ForeignKeyConstraint(["model_id"], ["mobile_models.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_devices_customer_id", "devices", ["customer_id"])
    op.create_index("idx_devices_model_id", "devices", ["model_id"])
    op.create_index("idx_devices_imei_1", "devices", ["imei_1"])
    op.create_index("idx_devices_imei_2", "devices", ["imei_2"])

    op.create_table(
        "service_categories",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("service_name", sa.String(length=120), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("default_price", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("service_name"),
    )

    op.create_table(
        "repair_jobs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("repair_reference", sa.String(length=40), nullable=False),
        sa.Column("customer_id", sa.Uuid(), nullable=False),
        sa.Column("device_id", sa.Uuid(), nullable=False),
        sa.Column("problem_description", sa.Text(), nullable=False),
        sa.Column("diagnosis", sa.Text(), nullable=True),
        sa.Column("device_condition", sa.Text(), nullable=True),
        sa.Column("accessories_received", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=40), nullable=False, server_default="received"),
        sa.Column("priority", sa.String(length=20), nullable=False, server_default="normal"),
        sa.Column("estimated_amount", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("agreed_amount", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("expected_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("delivered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("internal_notes", sa.Text(), nullable=True),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["created_by"], ["profiles.id"]),
        sa.ForeignKeyConstraint(["customer_id"], ["customers.id"]),
        sa.ForeignKeyConstraint(["device_id"], ["devices.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("repair_reference"),
    )
    op.create_index("idx_repair_jobs_reference", "repair_jobs", ["repair_reference"])
    op.create_index("idx_repair_jobs_customer_id", "repair_jobs", ["customer_id"])
    op.create_index("idx_repair_jobs_device_id", "repair_jobs", ["device_id"])
    op.create_index("idx_repair_jobs_status", "repair_jobs", ["status"])
    op.create_index("idx_repair_jobs_received_at", "repair_jobs", ["received_at"])
    op.create_index("idx_repair_jobs_deleted_at", "repair_jobs", ["deleted_at"])

    op.create_table(
        "repair_services",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("repair_id", sa.Uuid(), nullable=False),
        sa.Column("category_id", sa.BigInteger(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("quantity", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("unit_price", sa.Numeric(precision=12, scale=2), nullable=False, server_default="0.00"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["category_id"], ["service_categories.id"]),
        sa.ForeignKeyConstraint(["repair_id"], ["repair_jobs.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "payments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("repair_id", sa.Uuid(), nullable=False),
        sa.Column("amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("transaction_type", sa.String(length=20), nullable=False, server_default="receipt"),
        sa.Column("payment_method", sa.String(length=30), nullable=False, server_default="cash"),
        sa.Column("reference_number", sa.String(length=100), nullable=True),
        sa.Column("idempotency_key", sa.String(length=120), nullable=True),
        sa.Column("related_payment_id", sa.Uuid(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["created_by"], ["profiles.id"]),
        sa.ForeignKeyConstraint(["related_payment_id"], ["payments.id"]),
        sa.ForeignKeyConstraint(["repair_id"], ["repair_jobs.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key"),
    )
    op.create_index("idx_payments_repair_id", "payments", ["repair_id"])
    op.create_index("idx_payments_paid_at", "payments", ["paid_at"])
    op.create_index("idx_payments_method", "payments", ["payment_method"])

    op.create_table(
        "repair_status_history",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("repair_id", sa.Uuid(), nullable=False),
        sa.Column("old_status", sa.String(length=40), nullable=True),
        sa.Column("new_status", sa.String(length=40), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("changed_by", sa.Uuid(), nullable=True),
        sa.Column("changed_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["changed_by"], ["profiles.id"]),
        sa.ForeignKeyConstraint(["repair_id"], ["repair_jobs.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_status_history_repair_id", "repair_status_history", ["repair_id"])

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("actor_id", sa.Uuid(), nullable=True),
        sa.Column("entity_type", sa.String(length=60), nullable=False),
        sa.Column("entity_id", sa.String(length=80), nullable=False),
        sa.Column("action", sa.String(length=40), nullable=False),
        sa.Column(
            "old_values",
            sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql"),
            nullable=True,
        ),
        sa.Column(
            "new_values",
            sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql"),
            nullable=True,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["actor_id"], ["profiles.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_audit_logs_entity", "audit_logs", ["entity_type", "entity_id"])
    op.create_index("idx_audit_logs_created_at", "audit_logs", ["created_at"])

    op.create_table(
        "backup_logs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("backup_type", sa.String(length=30), nullable=False),
        sa.Column("storage_path", sa.Text(), nullable=True),
        sa.Column("file_size", sa.BigInteger(), nullable=True),
        sa.Column("checksum", sa.String(length=128), nullable=True),
        sa.Column("status", sa.String(length=30), nullable=False, server_default="running"),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "catalogue_import_logs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("source_name", sa.String(length=120), nullable=False),
        sa.Column("inserted_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("updated_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("skipped_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "shop_settings",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("shop_name", sa.String(length=150), nullable=False, server_default="Nanu Mobile Repairing"),
        sa.Column("phone", sa.String(length=40), nullable=True),
        sa.Column("email", sa.String(length=150), nullable=True),
        sa.Column("address", sa.Text(), nullable=True),
        sa.Column("timezone", sa.String(length=60), nullable=False, server_default="Asia/Kolkata"),
        sa.Column("currency", sa.String(length=10), nullable=False, server_default="INR"),
        sa.Column(
            "opening_hours",
            sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql"),
            nullable=True,
        ),
        sa.Column(
            "settings",
            sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql"),
            nullable=True,
        ),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("shop_settings")
    op.drop_table("catalogue_import_logs")
    op.drop_table("backup_logs")
    op.drop_index("idx_audit_logs_created_at", table_name="audit_logs")
    op.drop_index("idx_audit_logs_entity", table_name="audit_logs")
    op.drop_table("audit_logs")
    op.drop_index("idx_status_history_repair_id", table_name="repair_status_history")
    op.drop_table("repair_status_history")
    op.drop_index("idx_payments_method", table_name="payments")
    op.drop_index("idx_payments_paid_at", table_name="payments")
    op.drop_index("idx_payments_repair_id", table_name="payments")
    op.drop_table("payments")
    op.drop_table("repair_services")
    op.drop_index("idx_repair_jobs_deleted_at", table_name="repair_jobs")
    op.drop_index("idx_repair_jobs_received_at", table_name="repair_jobs")
    op.drop_index("idx_repair_jobs_status", table_name="repair_jobs")
    op.drop_index("idx_repair_jobs_device_id", table_name="repair_jobs")
    op.drop_index("idx_repair_jobs_customer_id", table_name="repair_jobs")
    op.drop_index("idx_repair_jobs_reference", table_name="repair_jobs")
    op.drop_table("repair_jobs")
    op.drop_table("service_categories")
    op.drop_index("idx_devices_imei_2", table_name="devices")
    op.drop_index("idx_devices_imei_1", table_name="devices")
    op.drop_index("idx_devices_model_id", table_name="devices")
    op.drop_index("idx_devices_customer_id", table_name="devices")
    op.drop_table("devices")
    op.drop_index("idx_model_aliases_manufacturer_code", table_name="mobile_model_aliases")
    op.drop_index("idx_model_aliases_model_id", table_name="mobile_model_aliases")
    op.drop_table("mobile_model_aliases")
    op.drop_index("idx_models_name", table_name="mobile_models")
    op.drop_index("idx_models_brand", table_name="mobile_models")
    op.drop_table("mobile_models")
    op.drop_table("mobile_brands")
    op.drop_index("idx_customers_deleted_at", table_name="customers")
    op.drop_index("idx_customers_full_name", table_name="customers")
    op.drop_index("idx_customers_phone", table_name="customers")
    op.drop_table("customers")
    op.drop_table("profiles")
