import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db.session import get_session_factory
from app.models.mobile_brand import MobileBrand
from app.models.mobile_model import MobileModel
from app.repositories.catalogue_repository import CatalogueRepository, normalize_catalogue_name

SUPPORTED_BRANDS = [
    "Apple",
    "Samsung",
    "Vivo",
    "OPPO",
    "Realme",
    "Xiaomi",
    "Redmi",
    "POCO",
    "OnePlus",
    "Motorola",
    "Nothing",
    "Google",
    "iQOO",
    "Infinix",
    "Tecno",
    "Honor",
    "Huawei",
    "Nokia",
    "Lava",
    "Micromax",
    "Itel",
    "Sony",
    "Asus",
    "Other",
]

STARTER_MODELS = {
    "Apple": ["iPhone 16 Pro", "iPhone 16", "iPhone 15 Pro", "iPhone 15", "iPhone 14", "iPhone 13", "iPhone 12", "iPhone 11"],
    "Samsung": ["Galaxy S24 Ultra", "Galaxy S24", "Galaxy S23", "Galaxy A55", "Galaxy A35", "Galaxy A15", "Galaxy M34", "Galaxy F54"],
    "Vivo": ["Vivo V40", "Vivo V30", "Vivo Y21", "Vivo T3", "Vivo X100"],
    "OPPO": ["Reno 12", "Reno 11", "F27 Pro+", "A3 Pro", "K12x"],
    "Realme": ["Realme 13 Pro+", "Realme 12 Pro", "Narzo 70", "Realme C65", "GT 6T"],
    "Xiaomi": ["Xiaomi 14", "Xiaomi 14 Civi", "Xiaomi 13 Pro"],
    "Redmi": ["Redmi Note 13 Pro+", "Redmi Note 13", "Redmi 13C", "Redmi 12 5G"],
    "POCO": ["POCO X6 Pro", "POCO F6", "POCO M6 Pro", "POCO C65"],
    "OnePlus": ["OnePlus 12", "OnePlus 12R", "OnePlus Nord 4", "OnePlus Nord CE 4"],
    "Motorola": ["Edge 50 Pro", "Moto G85", "Moto G64", "Moto G34"],
    "Nothing": ["Phone (2a)", "Phone (2)", "CMF Phone 1"],
    "Google": ["Pixel 9 Pro", "Pixel 9", "Pixel 8a", "Pixel 8", "Pixel 7a"],
    "iQOO": ["iQOO Z9", "iQOO Neo 9 Pro", "iQOO 12"],
    "Nokia": ["Nokia 105", "Nokia 110", "Nokia G42"],
    "Lava": ["Lava Agni 2", "Lava Blaze 5G", "Lava Hero 600"],
}


def seed_mobile_catalogue() -> tuple[int, int]:
    session_factory = get_session_factory()
    brands_added = 0
    models_added = 0

    with session_factory() as db:
        repo = CatalogueRepository(db)
        brand_map = {}

        for brand_name in SUPPORTED_BRANDS:
            norm = normalize_catalogue_name(brand_name)
            brand = repo.get_brand_by_normalized_name(norm)
            if not brand:
                brand = MobileBrand(brand_name=brand_name, normalized_name=norm, is_active=True)
                repo.create_brand(brand)
                brands_added += 1
            brand_map[brand_name] = brand

        for brand_name, models in STARTER_MODELS.items():
            brand = brand_map[brand_name]
            for model_name in models:
                norm_model = normalize_catalogue_name(model_name)
                if not repo.get_model_by_brand_and_norm(brand.id, norm_model):
                    repo.create_model(
                        MobileModel(
                            brand_id=brand.id,
                            model_name=model_name,
                            normalized_name=norm_model,
                            source_name="curated_starter",
                            is_custom=False,
                            is_active=True,
                        )
                    )
                    models_added += 1

        db.commit()
    return brands_added, models_added


if __name__ == "__main__":
    b_count, m_count = seed_mobile_catalogue()
    print(f"Seeded {b_count} brands and {m_count} starter models.")
