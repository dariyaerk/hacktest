import pandas as pd, pathlib, time, json

OUT_DIR = pathlib.Path("data/out"); OUT_DIR.mkdir(parents=True, exist_ok=True)

def ensure_export_fields(objs: list[dict]) -> list[dict]:
    wanted = ["seo_description","outreach_channel","outreach_message"]
    out = []
    for o in objs:
        row = o.copy()
        for k in wanted:
            row.setdefault(k, "")
        out.append(row)
    return out

COLUMN_ORDER = [
    "id","name","segment","region","address","lat","lon",
    "phone","email","website","instagram",
    "price_min_kzt","price_max_kzt","capacity",
    "rating_avg","rating_count","photos_count",
    "data_completeness","mentions","priority_score","priority_tier",
    "seo_description","outreach_channel","outreach_message","source"
]

def _reorder_columns(rows: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    for col in COLUMN_ORDER:
        if col not in df.columns:
            df[col] = ""
    other = [c for c in df.columns if c not in COLUMN_ORDER]
    df = df[COLUMN_ORDER + other]
    return df.fillna("")

def export_csv(objs: list[dict]) -> str:
    rows = ensure_export_fields(objs)
    df = _reorder_columns(rows)
    path = OUT_DIR / f"objects_{int(time.time())}.csv"
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return str(path)

def export_json(objs: list[dict]) -> str:
    rows = ensure_export_fields(objs)
    path = OUT_DIR / f"objects_{int(time.time())}.json"
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(path)
