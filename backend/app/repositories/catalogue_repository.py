import re
from typing import List, Optional, Tuple

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.catalogue_import_log import CatalogueImportLog
from app.models.mobile_brand import MobileBrand
from app.models.mobile_model import MobileModel
from app.models.mobile_model_alias import MobileModelAlias


def normalize_catalogue_name(name: str) -> str:
    """Normalize brand or model names consistently for deduplication and indexing."""
    return re.sub(r"\s+", " ", name.strip()).lower()


class CatalogueRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_brands(self, search: Optional[str] = None, active_only: bool = True) -> List[MobileBrand]:
        stmt = select(MobileBrand)
        if active_only:
            stmt = stmt.where(MobileBrand.is_active.is_(True))
        if search:
            term = search.strip()
            stmt = stmt.where(
                or_(
                    MobileBrand.brand_name.ilike(f"%{term}%"),
                    MobileBrand.normalized_name.ilike(f"%{term.lower()}%"),
                )
            )
        stmt = stmt.order_by(MobileBrand.brand_name.asc())
        return list(self.db.execute(stmt).scalars().all())

    def get_brand_by_id(self, brand_id: int) -> Optional[MobileBrand]:
        return self.db.execute(select(MobileBrand).where(MobileBrand.id == brand_id)).scalar_one_or_none()

    def get_brand_by_normalized_name(self, normalized_name: str) -> Optional[MobileBrand]:
        return self.db.execute(
            select(MobileBrand).where(MobileBrand.normalized_name == normalized_name)
        ).scalar_one_or_none()

    def create_brand(self, brand: MobileBrand) -> MobileBrand:
        self.db.add(brand)
        self.db.flush()
        return brand

    def get_model_by_id(self, model_id: int) -> Optional[MobileModel]:
        stmt = (
            select(MobileModel)
            .options(joinedload(MobileModel.brand), joinedload(MobileModel.aliases))
            .where(MobileModel.id == model_id)
        )
        return self.db.execute(stmt).unique().scalar_one_or_none()

    def get_model_by_brand_and_norm(self, brand_id: int, normalized_name: str) -> Optional[MobileModel]:
        return self.db.execute(
            select(MobileModel).where(
                MobileModel.brand_id == brand_id,
                MobileModel.normalized_name == normalized_name,
            )
        ).scalar_one_or_none()

    def search_models(
        self,
        brand_id: Optional[int] = None,
        search: Optional[str] = None,
        active_only: bool = True,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[MobileModel], int]:
        stmt = select(MobileModel).join(MobileBrand, MobileModel.brand_id == MobileBrand.id)
        if active_only:
            stmt = stmt.where(MobileModel.is_active.is_(True), MobileBrand.is_active.is_(True))
        if brand_id is not None:
            stmt = stmt.where(MobileModel.brand_id == brand_id)

        if search:
            term = search.strip()
            alias_subquery = (
                select(MobileModelAlias.model_id)
                .where(
                    or_(
                        MobileModelAlias.manufacturer_code.ilike(f"%{term}%"),
                        MobileModelAlias.device_code.ilike(f"%{term}%"),
                    )
                )
            )
            stmt = stmt.where(
                or_(
                    MobileModel.model_name.ilike(f"%{term}%"),
                    MobileModel.normalized_name.ilike(f"%{term.lower()}%"),
                    MobileModel.id.in_(alias_subquery),
                )
            )

        total = self.db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
        stmt = (
            stmt.options(joinedload(MobileModel.brand), joinedload(MobileModel.aliases))
            .order_by(MobileModel.is_custom.desc(), MobileModel.model_name.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        items = list(self.db.execute(stmt).unique().scalars().all())
        return items, total

    def create_model(self, model: MobileModel) -> MobileModel:
        self.db.add(model)
        self.db.flush()
        return model

    def list_import_logs(self, limit: int = 50) -> List[CatalogueImportLog]:
        stmt = select(CatalogueImportLog).order_by(CatalogueImportLog.created_at.desc()).limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def create_import_log(self, log: CatalogueImportLog) -> CatalogueImportLog:
        self.db.add(log)
        self.db.flush()
        return log
