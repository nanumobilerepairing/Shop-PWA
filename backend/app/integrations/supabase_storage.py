from typing import Optional

from supabase import Client, create_client

from app.core.config import Settings, get_settings
from app.core.exceptions import ServiceUnavailableError


class SupabaseStorageClient:
    """Private Supabase Storage bucket integration for encrypted database backups."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self.settings = settings or get_settings()

    def _get_client(self) -> Client:
        if not self.settings.SUPABASE_URL or not self.settings.SUPABASE_SERVICE_ROLE_KEY:
            raise ServiceUnavailableError("Supabase Storage credentials are not configured")
        return create_client(self.settings.SUPABASE_URL, self.settings.SUPABASE_SERVICE_ROLE_KEY)

    def upload_bytes(self, storage_path: str, payload: bytes, content_type: str = "application/octet-stream") -> str:
        client = self._get_client()
        bucket = self.settings.BACKUP_BUCKET
        client.storage.from_(bucket).upload(
            path=storage_path,
            file=payload,
            file_options={"content-type": content_type, "upsert": "false"},
        )
        return storage_path

    def create_signed_download_url(self, storage_path: str, expires_in: int = 300) -> str:
        client = self._get_client()
        bucket = self.settings.BACKUP_BUCKET
        res = client.storage.from_(bucket).create_signed_url(storage_path, expires_in)
        if isinstance(res, dict) and res.get("signedURL"):
            return res["signedURL"]
        if isinstance(res, dict) and res.get("signedUrl"):
            return res["signedUrl"]
        raise ServiceUnavailableError("Failed to generate signed download URL")

    def delete_object(self, storage_path: str) -> None:
        client = self._get_client()
        bucket = self.settings.BACKUP_BUCKET
        client.storage.from_(bucket).remove([storage_path])
