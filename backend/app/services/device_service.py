from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.device import Device
from app.repositories.catalogue_repository import CatalogueRepository
from app.repositories.customer_repository import CustomerRepository
from app.repositories.device_repository import DeviceRepository
from app.schemas.device import DeviceCreate, DeviceLookupResponse, DeviceResponse, DeviceUpdate
from app.services.audit_service import AuditService
from app.utils.datetime_utils import utc_now
from app.utils.imei_validator import mask_imei, normalize_imei


class DeviceService:
    """Customer mobile device management and duplicate IMEI detection."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = DeviceRepository(db)
        self.customer_repo = CustomerRepository(db)
        self.catalogue_repo = CatalogueRepository(db)
        self.audit = AuditService(db)

    def _to_response(self, device: Device) -> DeviceResponse:
        model = device.model
        brand = model.brand if model else None
        return DeviceResponse(
            id=device.id,
            customer_id=device.customer_id,
            model_id=device.model_id,
            brand_id=brand.id if brand else None,
            brand_name=brand.brand_name if brand else None,
            model_name=model.model_name if model else None,
            imei_1=device.imei_1,
            imei_2=device.imei_2,
            masked_imei_1=mask_imei(device.imei_1),
            masked_imei_2=mask_imei(device.imei_2),
            colour=device.colour,
            created_at=device.created_at,
            updated_at=device.updated_at,
        )

    def list_devices(
        self,
        search: Optional[str] = None,
        customer_id: Optional[UUID] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[DeviceResponse], int]:
        items, total = self.repo.search_and_list(search=search, customer_id=customer_id, page=page, page_size=page_size)
        return [self._to_response(d) for d in items], total

    def list_customer_devices(self, customer_id: UUID) -> List[DeviceResponse]:
        if not self.customer_repo.get_by_id(customer_id):
            raise NotFoundError("Customer not found")
        return [self._to_response(d) for d in self.repo.list_by_customer(customer_id)]

    def get_device(self, device_id: UUID) -> DeviceResponse:
        device = self.repo.get_by_id(device_id)
        if not device:
            raise NotFoundError("Device not found")
        return self._to_response(device)

    def register_device(self, payload: DeviceCreate, actor_id: Optional[UUID] = None) -> DeviceResponse:
        if not self.customer_repo.get_by_id(payload.customer_id):
            raise NotFoundError("Customer not found")
        if not self.catalogue_repo.get_model_by_id(payload.model_id):
            raise NotFoundError("Mobile model not found")

        device = Device(
            customer_id=payload.customer_id,
            model_id=payload.model_id,
            imei_1=payload.imei_1,
            imei_2=payload.imei_2,
            colour=payload.colour,
        )
        self.repo.create(device)
        self.audit.record(
            actor_id=actor_id,
            entity_type="device",
            entity_id=device.id,
            action="create",
            new_values={"customer_id": str(device.customer_id), "model_id": device.model_id},
        )
        self.db.commit()
        device = self.repo.get_by_id(device.id)
        return self._to_response(device)

    def update_device(self, device_id: UUID, payload: DeviceUpdate, actor_id: Optional[UUID] = None) -> DeviceResponse:
        device = self.repo.get_by_id(device_id)
        if not device:
            raise NotFoundError("Device not found")

        update_data = payload.model_dump(exclude_unset=True)
        if "model_id" in update_data and not self.catalogue_repo.get_model_by_id(update_data["model_id"]):
            raise NotFoundError("Mobile model not found")

        old_values = {"model_id": device.model_id, "imei_1": device.imei_1, "imei_2": device.imei_2, "colour": device.colour}
        for field, value in update_data.items():
            setattr(device, field, value)
        device.updated_at = utc_now()

        self.audit.record(
            actor_id=actor_id,
            entity_type="device",
            entity_id=device.id,
            action="update",
            old_values=old_values,
            new_values=update_data,
        )
        self.db.commit()
        device = self.repo.get_by_id(device.id)
        return self._to_response(device)

    def lookup_by_imei(self, imei: str) -> DeviceLookupResponse:
        cleaned = normalize_imei(imei)
        if not cleaned:
            return DeviceLookupResponse(found=False)

        devices = self.repo.find_by_imei(cleaned)
        if not devices:
            return DeviceLookupResponse(found=False)

        active_refs = self.repo.find_active_repair_refs_for_devices([d.id for d in devices])
        warning = None
        if active_refs:
            warning = f"Active repair already exists for this IMEI ({', '.join(active_refs)})"

        return DeviceLookupResponse(
            found=True,
            devices=[self._to_response(d) for d in devices],
            has_active_repair=bool(active_refs),
            active_repair_references=active_refs,
            warning=warning,
        )
