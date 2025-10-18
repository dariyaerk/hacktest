from difflib import SequenceMatcher
from math import radians, sin, cos, sqrt, atan2

def name_sim(a: str, b: str) -> float:
    return SequenceMatcher(a=(a or "").lower(), b=(b or "").lower()).ratio()

def haversine(lat1, lon1, lat2, lon2):
    if None in (lat1, lon1, lat2, lon2): return 1e9
    R=6371_000
    dlat=radians(lat2-lat1); dlon=radians(lon2-lon1)
    a=sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    return 2*R*atan2(sqrt(a), sqrt(1-a))

def dedupe(records: list[dict]) -> list[dict]:
    out = []
    seen_by_phone = {}
    for r in records:
        ph = r.get("phone")
        if ph and ph in seen_by_phone:
            continue
        merged = False
        for o in out:
            if haversine(r.get("lat"), r.get("lon"), o.get("lat"), o.get("lon")) < 200 and name_sim(r.get("name",""), o.get("name","")) > 0.9:
                merged = True; break
        if not merged:
            out.append(r)
            if ph: seen_by_phone[ph] = True
    return out
