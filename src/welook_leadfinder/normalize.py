import re
import pandas as pd

ALIASES = {
    "name": ["title", "name", "business_name"],
    "category": ["category", "categories"],
    "address": ["address", "complete_address"],
    "phone": ["phone", "phone_number"],
    "website": ["website", "web_site", "url"],
    "maps_url": ["link", "google_maps_url", "maps_url"],
    "place_id": ["place_id"],
    "rating": ["review_rating", "rating"],
    "reviews": ["review_count", "reviews"],
}

def _pick(row, names):
    for name in names:
        if name in row and pd.notna(row[name]) and str(row[name]).strip():
            return str(row[name]).strip()
    return ""

def _phone_key(value):
    return re.sub(r"\D", "", value or "")

def normalize_records(csv_path):
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    df.columns = [str(c).strip().lower() for c in df.columns]
    records = []
    seen = set()

    for _, row in df.iterrows():
        source = row.to_dict()
        item = {key: _pick(source, aliases) for key, aliases in ALIASES.items()}
        if not item["name"] and not item["phone"] and not item["address"]:
            continue

        phone_key = _phone_key(item["phone"])
        place_key = item["place_id"].lower()
        name_addr = (item["name"].lower(), item["address"].lower())
        dedupe_key = ("place", place_key) if place_key else (
            ("phone", phone_key) if phone_key else ("name_addr", *name_addr)
        )
        if dedupe_key in seen:
            continue
        seen.add(dedupe_key)

        item.update({
            "facebook_url": "",
            "instagram_url": "",
            "zalo_url": "",
            "whatsapp_url": "",
            "website_checked": "no",
            "contact_sources": "",
            "lead_status": "new",
        })
        records.append(item)

    return records
