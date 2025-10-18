import re
from typing import Any, Dict
import phonenumbers

def to_e164(raw_phone: str | None) -> str | None:
    if not raw_phone: return None
    digits = re.sub(r"[^\d+]", "", raw_phone)
    try:
        pn = phonenumbers.parse(digits, "KZ")
        if phonenumbers.is_valid_number(pn):
            return phonenumbers.format_number(pn, phonenumbers.PhoneNumberFormat.E164)
    except: pass
    return None

def normalize_from_2gis(item: Dict[str, Any], region: str) -> Dict[str, Any]:
    # поля 2GIS могут отличаться — аккуратно проверяем
    name = item.get("name") or item.get("title") or ""
    address = item.get("address_name") or item.get("address") or ""
    point = item.get("point") or item.get("geometry") or {}
    lat = point.get("lat") or point.get("latitude")
    lon = point.get("lon") or point.get("longitude")
    phone = None
    for p in item.get("phones", []) or []:
        phone = phone or to_e164(p.get("number") or p.get("formatted"))
    site = None
    sites = item.get("links", []) or []
    for l in sites:
        if "site" in (l.get("type") or ""):
            site = l.get("url")
    ig = None
    for l in sites:
        u = (l.get("url") or "").lower()
        if "instagram.com" in u:
            ig = u
    photos_count = len(item.get("photos", []) or [])
    rating = item.get("rating") or {}
    rating_avg = rating.get("value")
    rating_count = rating.get("count")

    return {
        "id": str(item.get("id") or item.get("hash") or f"{name}-{lat}-{lon}"),
        "name": name,
        "region": region,
        "address": address,
        "lat": float(lat) if lat else None,
        "lon": float(lon) if lon else None,
        "phone": phone,
        "website": site,
        "instagram": ig,
        "category_raw": item.get("rubric") or item.get("type"),
        "photos_count": int(photos_count),
        "rating_avg": rating_avg,
        "rating_count": rating_count,
    }
