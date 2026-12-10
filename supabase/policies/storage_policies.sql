-- Private Storage Bucket and Policies for Encrypted Database Backups

INSERT INTO storage.buckets (id, name, public)
VALUES ('database-backups', 'database-backups', false)
ON CONFLICT (id) DO NOTHING;

-- Deny all public access; only service-role backend/backup workers or owner may access private backups
CREATE POLICY "owner_read_backups" ON storage.objects
  FOR SELECT USING (
    bucket_id = 'database-backups'
    AND EXISTS (
      SELECT 1 FROM profiles
      WHERE id = auth.uid() AND is_active = TRUE AND LOWER(role) = 'owner'
    )
  );
