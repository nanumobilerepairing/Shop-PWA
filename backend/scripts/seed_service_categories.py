import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import select
from app.db.session import get_session_factory
from app.models.service_category import ServiceCategory

DEFAULT_SERVICE_CATEGORIES = [
    ("Display replacement", "Full LCD/OLED display assembly replacement."),
    ("Touchscreen replacement", "Digitizer / touch glass repair."),
    ("Battery replacement", "New battery installation and testing."),
    ("Charging port repair", "USB-C / Lightning / Micro-USB port repair or replacement."),
    ("Speaker and microphone repair", "Earpiece, loudspeaker, or mic replacement."),
    ("Camera repair", "Front/rear camera module or lens repair."),
    ("Motherboard repair", "IC, power rail, and logic board micro-soldering."),
    ("Software troubleshooting", "OS flashing, bootloop recovery, and software repair."),
    ("Network-related repair", "SIM slot, antenna, Wi-Fi, or baseband repair."),
    ("Water damage diagnosis", "Ultrasonic cleaning and liquid damage inspection."),
    ("Back panel replacement", "Rear glass or back housing replacement."),
    ("Button replacement", "Power, volume, or side key repair."),
    ("General diagnosis", "Comprehensive device inspection and fault identification."),
    ("Other services", "Custom or miscellaneous mobile repair work."),
]


def seed_service_categories() -> int:
    session_factory = get_session_factory()
    inserted = 0
    with session_factory() as db:
        for name, desc in DEFAULT_SERVICE_CATEGORIES:
            exists = db.execute(
                select(ServiceCategory).where(ServiceCategory.service_name == name)
            ).scalar_one_or_none()
            if not exists:
                db.add(ServiceCategory(service_name=name, description=desc, is_active=True))
                inserted += 1
        db.commit()
    return inserted


if __name__ == "__main__":
    count = seed_service_categories()
    print(f"Seeded {count} service categories.")
