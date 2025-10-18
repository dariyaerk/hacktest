import pandas as pd, pathlib, time, json

OUT_DIR = pathlib.Path("data/out"); OUT_DIR.mkdir(parents=True, exist_ok=True)

def export_csv(objs: list[dict]) -> str:
    df = pd.DataFrame(objs)
    path = OUT_DIR / f"objects_{int(time.time())}.csv"
    df.to_csv(path, index=False)
    return str(path)

def export_json(objs: list[dict]) -> str:
    path = OUT_DIR / f"objects_{int(time.time())}.json"
    path.write_text(json.dumps(objs, ensure_ascii=False, indent=2))
    return str(path)
