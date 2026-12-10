import csv
import io
from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.models.catalogue_import_log import CatalogueImportLog
from app.models.mobile_brand import MobileBrand
from app.models.mobile_model import MobileModel
from app.models.mobile_model_alias import MobileModelAlias
from app.repositories.catalogue_repository import CatalogueRepository, normalize_catalogue_name
from app.schemas.catalogue import (
    BrandCreate,
    BrandResponse,
    BrandUpdate,
    CatalogueImportResponse,
    ModelCreate,
    ModelResponse,
    ModelUpdate,
)
from app.services.audit_service import AuditService
from app.utils.datetime_utils import utc_now


class CatalogueService:
    """Mobile brand and model catalogue operations and controlled CSV imports."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = CatalogueRepository(db)
        self.audit = AuditService(db)

    @staticmethod
    def _model_to_response(model: MobileModel) -> ModelResponse:
        return ModelResponse(
            id=model.id,
            brand_id=model.brand_id,
            brand_name=model.brand.brand_name if model.brand else "",
            model_name=model.model_name,
            is_custom=model.is_custom,
            is_active=model.is_active,
            release_year=model.release_year,
            source_name=model.source_name,
            aliases=model.aliases,
        )

    def list_brands(self, search: Optional[str] = None, active_only: bool = True) -> List[BrandResponse]:
        return [BrandResponse.model_validate(b) for b in self.repo.list_brands(search=search, active_only=active_only)]

    def create_brand(self, payload: BrandCreate, actor_id: Optional[UUID] = None) -> BrandResponse:
        norm = normalize_catalogue_name(payload.brand_name)
        if self.repo.get_brand_by_normalized_name(norm):
            raise ConflictError(f"Brand '{payload.brand_name.strip()}' already exists")

        brand = MobileBrand(
            brand_name=payload.brand_name.strip(),
            normalized_name=norm,
            is_active=payload.is_active,
        )
        self.repo.create_brand(brand)
        self.audit.record(
            actor_id=actor_id,
            entity_type="mobile_brand",
            entity_id=brand.id,
            action="create",
            new_values={"brand_name": brand.brand_name},
        )
        self.db.commit()
        self.db.refresh(brand)
        return BrandResponse.model_validate(brand)

    def update_brand(self, brand_id: int, payload: BrandUpdate, actor_id: Optional[UUID] = None) -> BrandResponse:
        brand = self.repo.get_brand_by_id(brand_id)
        if not brand:
            raise NotFoundError("Brand not found")

        update_data = payload.model_dump(exclude_unset=True)
        if "brand_name" in update_data:
            new_name = update_data["brand_name"].strip()
            new_norm = normalize_catalogue_name(new_name)
            existing = self.repo.get_brand_by_normalized_name(new_norm)
            if existing and existing.id != brand.id:
                raise ConflictError(f"Brand '{new_name}' already exists")
            brand.brand_name = new_name
            brand.normalized_name = new_norm
        if "is_active" in update_data:
            brand.is_active = update_data["is_active"]

        self.audit.record(
            actor_id=actor_id,
            entity_type="mobile_brand",
            entity_id=brand.id,
            action="update",
            new_values=update_data,
        )
        self.db.commit()
        self.db.refresh(brand)
        return BrandResponse.model_validate(brand)

    def get_models_by_brand(
        self,
        brand_id: int,
        search: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[ModelResponse], int]:
        brand = self.repo.get_brand_by_id(brand_id)
        if not brand:
            raise NotFoundError("Brand not found")
        models, total = self.repo.search_models(brand_id=brand_id, search=search, page=page, page_size=page_size)
        return [self._model_to_response(m) for m in models], total

    def search_models(
        self,
        brand_id: Optional[int] = None,
        search: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[ModelResponse], int]:
        models, total = self.repo.search_models(brand_id=brand_id, search=search, page=page, page_size=page_size)
        return [self._model_to_response(m) for m in models], total

    def create_model(self, payload: ModelCreate, actor_id: Optional[UUID] = None) -> ModelResponse:
        brand = self.repo.get_brand_by_id(payload.brand_id)
        if not brand:
            raise NotFoundError("Brand not found")

        clean_name = payload.model_name.strip()
        norm = normalize_catalogue_name(clean_name)
        if self.repo.get_model_by_brand_and_norm(payload.brand_id, norm):
            raise ConflictError(f"Model '{clean_name}' already exists for {brand.brand_name}")

        model = MobileModel(
            brand_id=payload.brand_id,
            model_name=clean_name,
            normalized_name=norm,
            release_year=payload.release_year,
            source_name="custom_shop" if payload.is_custom else "manual",
            is_custom=payload.is_custom,
            is_active=True,
        )
        self.repo.create_model(model)

        if payload.manufacturer_code or payload.device_code or payload.region:
            alias = MobileModelAlias(
                model_id=model.id,
                manufacturer_code=payload.manufacturer_code,
                device_code=payload.device_code,
                region=payload.region,
            )
            self.db.add(alias)

        self.audit.record(
            actor_id=actor_id,
            entity_type="mobile_model",
            entity_id=model.id,
            action="create",
            new_values={"brand_id": model.brand_id, "model_name": model.model_name, "is_custom": model.is_custom},
        )
        self.db.commit()
        created = self.repo.get_model_by_id(model.id)
        return self._model_to_response(created)

    def update_model(self, model_id: int, payload: ModelUpdate, actor_id: Optional[UUID] = None) -> ModelResponse:
        model = self.repo.get_model_by_id(model_id)
        if not model:
            raise NotFoundError("Model not found")

        update_data = payload.model_dump(exclude_unset=True)
        if "model_name" in update_data:
            new_name = update_data["model_name"].strip()
            new_norm = normalize_catalogue_name(new_name)
            existing = self.repo.get_model_by_brand_and_norm(model.brand_id, new_norm)
            if existing and existing.id != model.id:
                raise ConflictError(f"Model '{new_name}' already exists for this brand")
            model.model_name = new_name
            model.normalized_name = new_norm
        if "release_year" in update_data:
            model.release_year = update_data["release_year"]
        if "is_active" in update_data:
            model.is_active = update_data["is_active"]
        model.updated_at = utc_now()

        self.audit.record(
            actor_id=actor_id,
            entity_type="mobile_model",
            entity_id=model.id,
            action="update",
            new_values=update_data,
        )
        self.db.commit()
        updated = self.repo.get_model_by_id(model.id)
        return self._model_to_response(updated)

    def import_csv(
        self,
        csv_content: bytes,
        source_name: str = "csv_upload",
        source_url: Optional[str] = None,
        actor_id: Optional[UUID] = None,
    ) -> CatalogueImportResponse:
        """
        Import mobile brands and models from CSV.

        Preserves existing IDs and never overwrites custom shop models (is_custom = True).
        Supports columns: brand / Retail Branding, model_name / Marketing Name,
        manufacturer_code / Model, device_code / Device, release_year.
        """
        try:
            text = csv_content.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = csv_content.decode("latin-1")

        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames:
            raise ValidationError("CSV file has no header row")

        normalized_headers = {h.strip().lower(): h for h in reader.fieldnames if h}
        brand_col = normalized_headers.get("brand") or normalized_headers.get("retail branding") or normalized_headers.get("brand_name")
        model_col = normalized_headers.get("model_name") or normalized_headers.get("marketing name") or normalized_headers.get("model")
        code_col = normalized_headers.get("manufacturer_code") or normalized_headers.get("model")
        device_col = normalized_headers.get("device_code") or normalized_headers.get("device")
        year_col = normalized_headers.get("release_year")

        if not brand_col or not model_col:
            raise ValidationError("CSV must contain brand ('brand' or 'Retail Branding') and model ('model_name' or 'Marketing Name') columns")

        inserted = 0
        updated = 0
        skipped = 0

        for row in reader:
            raw_brand = (row.get(brand_col) or "").strip()
            raw_model = (row.get(model_col) or "").strip()
            if not raw_brand or not raw_model:
                skipped += 1
                continue

            brand_norm = normalize_catalogue_name(raw_brand)
            brand = self.repo.get_brand_by_normalized_name(brand_norm)
            if not brand:
                brand = MobileBrand(brand_name=raw_brand, normalized_name=brand_norm, is_active=True)
                self.repo.create_brand(brand)

            model_norm = normalize_catalogue_name(raw_model)
            model = self.repo.get_model_by_brand_and_norm(brand.id, model_norm)
            mfg_code = (row.get(code_col) or "").strip() if code_col else None
            dev_code = (row.get(device_col) or "").strip() if device_col else None
            year_val = None
            if year_col and (row.get(year_col) or "").strip().isdigit():
                year_val = int(row[year_col].strip())

            if model:
                if model.is_custom:
                    # Never overwrite manually added custom records (Section 9.10 / 30.11)
                    skipped += 1
                    continue
                changed = False
                if source_name and model.source_name != source_name:
                    model.source_name = source_name
                    changed = True
                if source_url and model.source_url != source_url:
                    model.source_url = source_url
                    changed = True
                if year_val and model.release_year != year_val:
                    model.release_year = year_val
                    changed = True
                if changed:
                    model.updated_at = utc_now()
                    updated += 1
                else:
                    skipped += 1
            else:
                model = MobileModel(
                    brand_id=brand.id,
                    model_name=raw_model,
                    normalized_name=model_norm,
                    release_year=year_val,
                    source_name=source_name,
                    source_url=source_url,
                    is_custom=False,
                    is_active=True,
                )
                self.repo.create_model(model)
                inserted += 1

            if mfg_code or dev_code:
                existing_alias = any(
                    a.manufacturer_code == mfg_code and a.device_code == dev_code for a in model.aliases
                )
                if not existing_alias:
                    self.db.add(
                        MobileModelAlias(
                            model_id=model.id,
                            manufacturer_code=mfg_code or None,
                            device_code=dev_code or None,
                        )
                    )

        log = CatalogueImportLog(
            source_name=source_name,
            inserted_count=inserted,
            updated_count=updated,
            skipped_count=skipped,
            status="success",
        )
        self.repo.create_import_log(log)
        self.audit.record(
            actor_id=actor_id,
            entity_type="catalogue_import",
            entity_id=log.id,
            action="create",
            new_values={"source_name": source_name, "inserted": inserted, "updated": updated, "skipped": skipped},
        )
        self.db.commit()
        self.db.refresh(log)
        return CatalogueImportResponse.model_validate(log)

    def list_import_logs(self) -> List[CatalogueImportResponse]:
        return [CatalogueImportResponse.model_validate(log) for log in self.repo.list_import_logs()]
