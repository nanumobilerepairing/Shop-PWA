import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import get_settings
from app.services.backup_service import decrypt_and_verify_backup


def verify_backup_file(file_path: Path, expected_checksum: str) -> int:
    settings = get_settings()
    encrypted_bytes = file_path.read_bytes()
    plaintext = decrypt_and_verify_backup(encrypted_bytes, expected_checksum, settings.BACKUP_ENCRYPTION_KEY)
    return len(plaintext)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Verify checksum and decrypt an encrypted backup archive")
    parser.add_argument("--file", required=True, type=Path)
    parser.add_argument("--checksum", required=True)
    args = parser.parse_args()
    plain_size = verify_backup_file(args.file, args.checksum)
    print(f"Backup verified successfully. Decrypted payload size: {plain_size} bytes")
