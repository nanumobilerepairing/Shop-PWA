from dataclasses import dataclass
from typing import Optional


@dataclass
class ExternalBackupResult:
    uploaded: bool
    provider: str
    location: Optional[str] = None
    message: Optional[str] = None


class ExternalBackupAdapter:
    """
    Adapter for optional independent encrypted cloud backup copy (Section 16.9).

    External backup provider is pending final selection (Section 31); when configured,
    an independent encrypted copy is dispatched here without storing plaintext credentials.
    """

    def upload_encrypted_copy(self, filename: str, encrypted_bytes: bytes, checksum: str) -> ExternalBackupResult:
        return ExternalBackupResult(
            uploaded=False,
            provider="unconfigured",
            location=None,
            message="Independent external backup provider not yet configured",
        )
