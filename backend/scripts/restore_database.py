import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import get_settings
from app.services.backup_service import decrypt_and_verify_backup


def validate_and_inspect_restore(file_path: Path, expected_checksum: str, confirm_restore: bool) -> dict:
    """
    Controlled recovery verification workflow (Section 16.10).

    Verifies checksum and decrypts payload into memory to validate JSON structure before
    any production write is permitted.
    """
    settings = get_settings()
    encrypted_bytes = file_path.read_bytes()
    plaintext = decrypt_and_verify_backup(encrypted_bytes, expected_checksum, settings.BACKUP_ENCRYPTION_KEY)
    snapshot = json.loads(plaintext.decode("utf-8"))

    if "tables" not in snapshot:
        raise ValueError("Invalid backup snapshot structure: missing 'tables'")

    counts = {table: len(rows) for table, rows in snapshot["tables"].items()}
    if not confirm_restore:
        return {"dry_run": True, "exported_at": snapshot.get("exported_at"), "table_counts": counts}

    return {"dry_run": False, "validated_for_restore": True, "table_counts": counts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Controlled backup recovery validation tool")
    parser.add_argument("--file", required=True, type=Path)
    parser.add_argument("--checksum", required=True)
    parser.add_argument("--confirm-restore", action="store_true")
    args = parser.parse_args()
    summary = validate_and_inspect_restore(args.file, args.checksum, args.confirm_restore)
    print(json.dumps(summary, indent=2))
