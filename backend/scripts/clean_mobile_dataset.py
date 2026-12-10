import argparse
import csv
import re
from pathlib import Path
from typing import Dict, List

BRAND_ALIASES = {
    "xiaomi": "Xiaomi",
    "redmi": "Redmi",
    "poco": "POCO",
    "oppo": "OPPO",
    "vivo": "Vivo",
    "samsung": "Samsung",
    "apple": "Apple",
    "realme": "Realme",
    "oneplus": "OnePlus",
    "motorola": "Motorola",
    "moto": "Motorola",
    "nothing": "Nothing",
    "google": "Google",
    "iqoo": "iQOO",
    "infinix": "Infinix",
    "tecno": "Tecno",
    "honor": "Honor",
    "huawei": "Huawei",
    "nokia": "Nokia",
    "lava": "Lava",
    "micromax": "Micromax",
    "itel": "Itel",
    "sony": "Sony",
    "asus": "Asus",
}


def normalize_brand(raw_brand: str) -> str:
    cleaned = re.sub(r"\s+", " ", raw_brand.strip())
    return BRAND_ALIASES.get(cleaned.lower(), cleaned)


def clean_dataset_csv(input_path: Path, output_path: Path) -> Dict[str, int]:
    """Clean and normalize a raw mobile device CSV dataset (e.g. Google Supported Devices)."""
    raw_bytes = input_path.read_bytes()
    for encoding in ("utf-8-sig", "utf-16", "latin-1"):
        try:
            text = raw_bytes.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError("Unable to decode input CSV with supported encodings")

    reader = csv.DictReader(text.splitlines())
    if not reader.fieldnames:
        raise ValueError("Input CSV has no headers")

    headers = {h.strip().lower(): h for h in reader.fieldnames if h}
    brand_col = headers.get("retail branding") or headers.get("brand") or headers.get("brand_name")
    model_col = headers.get("marketing name") or headers.get("model_name")
    code_col = headers.get("model") or headers.get("manufacturer_code")
    device_col = headers.get("device") or headers.get("device_code")

    if not brand_col or not model_col:
        raise ValueError("CSV missing required brand or marketing name columns")

    seen = set()
    cleaned_rows: List[Dict[str, str]] = []
    skipped = 0

    for row in reader:
        raw_brand = (row.get(brand_col) or "").strip()
        raw_model = (row.get(model_col) or "").strip()
        if not raw_brand or not raw_model:
            skipped += 1
            continue

        brand = normalize_brand(raw_brand)
        model_name = re.sub(r"\s+", " ", raw_model)
        key = (brand.lower(), model_name.lower())
        if key in seen:
            skipped += 1
            continue
        seen.add(key)

        cleaned_rows.append(
            {
                "brand": brand,
                "model_name": model_name,
                "manufacturer_code": (row.get(code_col) or "").strip() if code_col else "",
                "device_code": (row.get(device_col) or "").strip() if device_col else "",
            }
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["brand", "model_name", "manufacturer_code", "device_code"])
        writer.writeheader()
        writer.writerows(cleaned_rows)

    return {"kept": len(cleaned_rows), "skipped": skipped}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Clean and normalize raw mobile catalogue CSV")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    stats = clean_dataset_csv(args.input, args.output)
    print(f"Dataset cleaned: {stats}")
