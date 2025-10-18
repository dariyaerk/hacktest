LUX = ["lux","premium","spa","панорамные купола","купольный дом"]
FAMILY = ["семейн","детская площадка","кухня","доступные цены"]
ECO = ["эко","eco-friendly","без пластика","солнечны"]
ETHNO = ["юрта","этно","аул","националь"]
MOUNTAIN = ["горн","chalet","в горах","ущелье","перевал"]

def classify_segment(rec: dict) -> str:
    text = " ".join([rec.get("name",""), rec.get("category_raw",""), rec.get("address","")]).lower()
    price_min = rec.get("price_min_kzt")
    if any(k in text for k in ETHNO): return "ethno_yurt"
    if price_min and price_min >= 60000: return "lux_glamping"
    if any(k in text for k in LUX): return "lux_glamping"
    if any(k in text for k in ECO): return "eco"
    if any(k in text for k in MOUNTAIN): return "mountain_cabin"
    if any(k in text for k in FAMILY): return "family_guesthouse"
    return "family_guesthouse"
