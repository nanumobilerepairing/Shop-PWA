import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db.session import get_session_factory
from app.services.backup_service import BackupService


def main() -> None:
    parser = argparse.ArgumentParser(description="Create encrypted cloud database backup")
    parser.add_argument("--type", dest="backup_type", default="daily", choices=["daily", "weekly", "monthly", "manual"])
    args = parser.parse_args()

    session_factory = get_session_factory()
    with session_factory() as db:
        result = BackupService(db).trigger_manual_backup(backup_type=args.backup_type)
        print(
            f"Backup {result.id} status={result.status} path={result.storage_path} "
            f"size={result.file_size} checksum={result.checksum}"
        )


if __name__ == "__main__":
    main()
