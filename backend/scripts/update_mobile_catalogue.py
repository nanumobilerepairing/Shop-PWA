import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db.session import get_session_factory
from app.services.catalogue_service import CatalogueService


def run_catalogue_update(csv_path: Path, source_name: str, source_url: str | None = None) -> None:
    if not csv_path.exists():
        raise FileNotFoundError(f"Catalogue CSV not found: {csv_path}")

    content = csv_path.read_bytes()
    session_factory = get_session_factory()
    with session_factory() as db:
        result = CatalogueService(db).import_csv(
            csv_content=content,
            source_name=source_name,
            source_url=source_url,
        )
        print(
            f"Catalogue update completed ({result.source_name}): "
            f"inserted={result.inserted_count}, updated={result.updated_count}, skipped={result.skipped_count}"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run controlled mobile catalogue update from processed CSV")
    parser.add_argument("--csv", required=True, type=Path)
    parser.add_argument("--source-name", default="automated_weekly_sync")
    parser.add_argument("--source-url", default=None)
    args = parser.parse_args()
    run_catalogue_update(args.csv, args.source_name, args.source_url)
