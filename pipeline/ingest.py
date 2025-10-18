import os, json, pathlib, time, math, random
import httpx
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("DGIS_API_KEY")
if not API_KEY:
    raise RuntimeError("Нет DGIS_API_KEY в .env")

RAW_DIR = pathlib.Path("data/raw"); RAW_DIR.mkdir(parents=True, exist_ok=True)

# при необходимости подправь эндпоинт по доке 2GIS
DGIS_URL = "https://catalog.api.2gis.com/3.0/items"

QUERIES = ["глэмпинг","юрта","гостевой дом","эко-коттедж","eco lodge","mountain cabin"]

def safe_name(s: str) -> str:
    # безопасное имя файла (убираем пробелы/слэши/двоеточия и т.п.)
    return "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in s)

def _req(params, retries: int = 3, backoff: float = 0.8):
    last_err = None
    for i in range(retries):
        try:
            with httpx.Client(timeout=30) as client:
                r = client.get(DGIS_URL, params=params)
                r.raise_for_status()
                return r.json()
        except Exception as e:
            last_err = e
            sleep_for = backoff * (2 ** i) + random.uniform(0, 0.2)
            time.sleep(sleep_for)
    raise last_err

def search_region(region: str, page: int = 1, page_size: int = 50, query: str = ""):
    params = {
        "q": query,
        "city": region,
        "page": page,
        "page_size": page_size,
        "key": API_KEY,
    }
    return _req(params)

def batch_collect(regions: list[str], max_pages: int = 2) -> list[dict]:
    results = []
    for reg in regions:
        for q in QUERIES:
            for p in range(1, max_pages + 1):
                try:
                    data = search_region(reg, page=p, query=q)

                    # записываем БАЙТЫ в utf-8, чтобы не зависеть от системной кодировки
                    fname = f"{safe_name(reg)}_{safe_name(q)}_p{p}.json"
                    (RAW_DIR / fname).write_bytes(
                        json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
                    )

                    results.append({"region": reg, "query": q, "page": p, "payload": data})

                    # если в ответе нет элементов — дальше по этой паре region/query можно не идти
                    items = (
                        data.get("result", {}).get("items")
                        or data.get("items")
                        or data.get("result")
                        or []
                    )
                    if not items:
                        break

                    time.sleep(0.4)  # бережём rate-limit
                except Exception as e:
                    print("ERR", reg, q, p, e)
                    break
    return results

if __name__ == "__main__":
    regions = [r.strip() for r in os.getenv("REGIONS", "Алматы").split(",")]
    batch_collect(regions, max_pages=2)
