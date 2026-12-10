-- Row Level Security policies for Nanu Mobile Repairing (Supabase PostgreSQL)
-- Note: Alembic manages table DDL; this file defines Supabase RLS policies.

ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE customers ENABLE ROW LEVEL SECURITY;
ALTER TABLE mobile_brands ENABLE ROW LEVEL SECURITY;
ALTER TABLE mobile_models ENABLE ROW LEVEL SECURITY;
ALTER TABLE mobile_model_aliases ENABLE ROW LEVEL SECURITY;
ALTER TABLE devices ENABLE ROW LEVEL SECURITY;
ALTER TABLE repair_jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE service_categories ENABLE ROW LEVEL SECURITY;
ALTER TABLE repair_services ENABLE ROW LEVEL SECURITY;
ALTER TABLE payments ENABLE ROW LEVEL SECURITY;
ALTER TABLE repair_status_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE backup_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE catalogue_import_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE shop_settings ENABLE ROW LEVEL SECURITY;

-- Helper function to check active staff membership
CREATE OR REPLACE FUNCTION public.is_active_staff()
RETURNS BOOLEAN
LANGUAGE sql
STABLE
SECURITY DEFINER
AS $$
  SELECT EXISTS (
    SELECT 1 FROM profiles
    WHERE id = auth.uid() AND is_active = TRUE
  );
$$;

CREATE OR REPLACE FUNCTION public.is_shop_owner()
RETURNS BOOLEAN
LANGUAGE sql
STABLE
SECURITY DEFINER
AS $$
  SELECT EXISTS (
    SELECT 1 FROM profiles
    WHERE id = auth.uid() AND is_active = TRUE AND LOWER(role) = 'owner'
  );
$$;

-- Profiles: staff can view own profile; owner manages all profiles
CREATE POLICY "staff_read_own_profile" ON profiles
  FOR SELECT USING (id = auth.uid() OR public.is_shop_owner());

-- Operational tables: active staff only
CREATE POLICY "active_staff_customers" ON customers
  FOR ALL USING (public.is_active_staff()) WITH CHECK (public.is_active_staff());

CREATE POLICY "active_staff_devices" ON devices
  FOR ALL USING (public.is_active_staff()) WITH CHECK (public.is_active_staff());

CREATE POLICY "active_staff_repairs" ON repair_jobs
  FOR ALL USING (public.is_active_staff()) WITH CHECK (public.is_active_staff());

CREATE POLICY "active_staff_repair_services" ON repair_services
  FOR ALL USING (public.is_active_staff()) WITH CHECK (public.is_active_staff());

CREATE POLICY "active_staff_status_history" ON repair_status_history
  FOR ALL USING (public.is_active_staff()) WITH CHECK (public.is_active_staff());

-- Catalogue & service categories: active staff read, owner/employee write enforced in FastAPI
CREATE POLICY "active_staff_brands_read" ON mobile_brands
  FOR SELECT USING (public.is_active_staff());

CREATE POLICY "active_staff_models_read" ON mobile_models
  FOR SELECT USING (public.is_active_staff());

CREATE POLICY "active_staff_aliases_read" ON mobile_model_aliases
  FOR SELECT USING (public.is_active_staff());

CREATE POLICY "active_staff_categories_read" ON service_categories
  FOR SELECT USING (public.is_active_staff());

-- Financial & Owner-restricted tables
CREATE POLICY "authorized_staff_payments" ON payments
  FOR ALL USING (
    EXISTS (
      SELECT 1 FROM profiles
      WHERE id = auth.uid() AND is_active = TRUE AND LOWER(role) IN ('owner', 'employee')
    )
  );

CREATE POLICY "owner_only_audit_logs" ON audit_logs
  FOR SELECT USING (public.is_shop_owner());

CREATE POLICY "owner_only_backup_logs" ON backup_logs
  FOR ALL USING (public.is_shop_owner());

CREATE POLICY "owner_only_settings" ON shop_settings
  FOR ALL USING (public.is_shop_owner());
