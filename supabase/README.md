# Supabase Configuration & Policies

- `config.toml`: Project settings (public signup disabled).
- `policies/database_policies.sql`: Row Level Security policies for all tables.
- `policies/storage_policies.sql`: Private `database-backups` bucket configuration.
- `seeds/initial_settings.sql`: Initial `shop_settings` and default `service_categories`.

> **Note:** Alembic (`backend/migrations/`) is the primary schema migration system. Apply RLS policies after running Alembic migrations.
