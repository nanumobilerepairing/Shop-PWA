from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, require_authorized_staff
from app.db.session import get_db
from app.schemas.auth import StaffProfileResponse
from app.schemas.catalogue import CatalogueImportResponse
from app.services.catalogue_service import CatalogueService

router = APIRouter(prefix="/catalogue", tags=["Mobile Catalogue"])


@router.post("/import", response_model=CatalogueImportResponse)
async def import_catalogue_csv(
    file: UploadFile = File(...),
    source_name: str = Form(default="csv_upload"),
    source_url: Optional[str] = Form(default=None),
    db: Session = Depends(get_db),
    current_user: StaffProfileResponse = Depends(require_authorized_staff),
) -> CatalogueImportResponse:
    content = await file.read()
    return CatalogueService(db).import_csv(
        csv_content=content,
        source_name=source_name,
        source_url=source_url,
        actor_id=current_user.id,
    )


@router.get("/import-logs", response_model=List[CatalogueImportResponse])
def list_import_logs(
    db: Session = Depends(get_db),
    _: StaffProfileResponse = Depends(get_current_user),
) -> List[CatalogueImportResponse]:
    return CatalogueService(db).list_import_logs()
