def score(rec: dict) -> tuple[float, str]:
    A = rec.get("social_activity", 0.0)  # если нет, пусть 0
    essentials = ["phone","website","instagram","photos_count"]
    filled = sum(1 for f in essentials if rec.get(f))
    C = filled / len(essentials)
    P = min(1.0, (rec.get("mentions",0)/10 + (rec.get("rating_count",0) or 0)/50))
    seg = rec.get("segment")
    price = rec.get("price_min_kzt") or 0
    capacity = rec.get("capacity") or 0
    if seg == "lux_glamping":
        O = min(1.0, price/150000)
    else:
        O = 0.5*min(1.0, capacity/20) + 0.5*(1 - min(1.0, price/60000))
    F = 1.0 if seg in {"lux_glamping","family_guesthouse","eco","ethno_yurt","mountain_cabin"} else 0.6
    M = 1.0 if rec.get("website") and (rec.get("photos_count",0) >= 5) else 0.4
    S = 10*(0.2*A + 0.2*C + 0.2*P + 0.15*O + 0.15*F + 0.1*M)
    tier = "hot" if S>=7.5 else ("warm" if S>=5.5 else "cold")
    return round(S,1), tier
