import os, json, glob
import streamlit as st
from dotenv import load_dotenv
from pipeline.ingest import batch_collect
from pipeline.normalize import normalize_from_2gis
from pipeline.dedupe import dedupe
from pipeline.classify import classify_segment
from pipeline.score import score
from pipeline.export import export_csv, export_json
from pipeline.report import build_report

load_dotenv()

st.set_page_config(page_title="mytravel MVP", layout="wide")
st.title("mytravel.kz — MVP Data Agents")

regions = [r.strip() for r in os.getenv("REGIONS","Алматы").split(",")]

col1, col2, col3 = st.columns(3)
if col1.button("1) Собрать (2GIS)"):
    batch_collect(regions, max_pages=2)
    st.success("Сырые данные сохранены в data/raw/")

# собрать все сырые json в одну ленту (зависит от формата 2GIS)
raw_files = glob.glob("data/raw/*.json")
raw_items = []
for f in raw_files:
    try:
        data = json.loads(open(f, "r", encoding="utf-8").read())
        # Попробуем вытащить список из типичных мест:
        items = data.get("result", {}).get("items") or data.get("items") or data.get("result") or []
        region = os.path.basename(f).split("_")[0]
        for it in items:
            raw_items.append((region, it))
    except Exception as e:
        st.write("Ошибка парсинга", f, e)

norm = [normalize_from_2gis(it, region=rg) for rg,it in raw_items]
unique = dedupe(norm)

# сегментация + скоринг
for o in unique:
    o["segment"] = classify_segment(o)
    s, tier = score(o)
    o["priority_score"] = s
    o["priority_tier"] = tier

st.subheader(f"Найдено объектов: {len(unique)}")
seg = st.multiselect("Фильтр сегментов", ["lux_glamping","family_guesthouse","eco","ethno_yurt","mountain_cabin"])
tier = st.multiselect("Приоритет", ["hot","warm","cold"])
min_score = st.slider("Мин. score", 0.0, 10.0, 0.0, 0.5)

view = [o for o in unique
        if (not seg or o.get("segment") in seg)
        and (not tier or o.get("priority_tier") in tier)
        and (o.get("priority_score") or 0) >= min_score]

st.dataframe(view, use_container_width=True)

c1, c2, c3 = st.columns(3)
if c1.button("Экспорт CSV"):
    path = export_csv(view)
    st.success(f"CSV сохранён: {path}")
if c2.button("Экспорт JSON"):
    path = export_json(view)
    st.success(f"JSON сохранён: {path}")
if c3.button("Сделать отчёт"):
    path = build_report(view)
    st.success(f"Отчёт сохранён: {path}")
