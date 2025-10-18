import os, json, glob, io
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from pipeline.ingest import batch_collect
from pipeline.normalize import normalize_from_2gis
from pipeline.dedupe import dedupe
from pipeline.classify import classify_segment
from pipeline.score import score
from pipeline.export import export_csv, export_json
from pipeline.report import build_report
from pipeline.generate import make_seo_description, make_outreach

load_dotenv()
st.set_page_config(page_title="mytravel MVP", layout="wide")
st.title("mytravel.kz — MVP Data Agents")

regions = [r.strip() for r in os.getenv("REGIONS","Алматы").split(",")]

# устойчивое чтение JSON
def load_json_any_encoding(path: str):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except UnicodeDecodeError:
        raw = open(path, "rb").read()
        for enc in ("utf-8","cp1251"):
            try:
                return json.loads(raw.decode(enc))
            except UnicodeDecodeError:
                continue
        return json.loads(raw.decode("utf-8", errors="ignore"))

col1, col2, col3 = st.columns(3)
if col1.button("1) Собрать (2GIS)"):
    batch_collect(regions, max_pages=2)
    st.success("Сырые данные сохранены в data/raw/")

# собрать все сырые json
raw_files = glob.glob("data/raw/*.json")
raw_items = []
for f in raw_files:
    try:
        data = load_json_any_encoding(f)
        items = data.get("result", {}).get("items") or data.get("items") or data.get("result") or []
        region = os.path.basename(f).split("_")[0]
        for it in items:
            raw_items.append((region, it))
    except Exception as e:
        st.write("Ошибка парсинга", f, e)

# нормализация и дедуп
norm = [normalize_from_2gis(it, region=rg) for rg,it in raw_items]
unique = dedupe(norm)

# сегментация + скоринг
for o in unique:
    o["segment"] = classify_segment(o)
    s, tier = score(o)
    o["priority_score"] = s
    o["priority_tier"] = tier

st.subheader(f"Найдено объектов: {len(unique)}")
seg = st.multiselect("Фильтр сегментов",
                     ["lux_glamping","family_guesthouse","eco","ethno_yurt","mountain_cabin"])
tier = st.multiselect("Приоритет", ["hot","warm","cold"])
min_score = st.slider("Мин. score", 0.0, 10.0, 0.0, 0.5)

view = [o for o in unique
        if (not seg or o.get("segment") in seg)
        and (not tier or o.get("priority_tier") in tier)
        and (o.get("priority_score") or 0) >= min_score]

st.dataframe(view, use_container_width=True)

# карточка
st.subheader("Карточка объекта (детали + тексты)")
if view:
    idx = st.number_input("Индекс строки", min_value=0, max_value=len(view)-1, value=0, step=1)
    obj = view[int(idx)]

    if not obj.get("seo_description"):
        obj["seo_description"] = make_seo_description(obj)
    if not obj.get("outreach_message") or not obj.get("outreach_channel"):
        ch, msg = make_outreach(obj)
        obj["outreach_channel"] = ch
        obj["outreach_message"] = msg

    st.markdown(f"**{obj.get('name','')}** — {obj.get('segment','')}, {obj.get('region','')}")
    st.text_area("SEO-описание (150–300 слов)", value=obj["seo_description"], height=220)
    st.text_input("Канал outreach", value=obj["outreach_channel"])
    st.text_area("Сообщение владельцу", value=obj["outreach_message"], height=160)
else:
    st.info("Отфильтруйте список или соберите данные, чтобы увидеть карточки.")

# хелпер перед экспортом
def _ensure_texts(rows: list[dict]) -> list[dict]:
    out = []
    for o in rows:
        x = o.copy()
        if not x.get("seo_description"):
            x["seo_description"] = make_seo_description(x)
        if not x.get("outreach_message") or not x.get("outreach_channel"):
            ch, msg = make_outreach(x)
            x["outreach_channel"] = ch
            x["outreach_message"] = msg
        out.append(x)
    return out

c1, c2, c3 = st.columns(3)
if c1.button("Экспорт CSV"):
    path = export_csv(_ensure_texts(view))
    st.success(f"CSV сохранён: {path}")
if c2.button("Экспорт JSON"):
    path = export_json(_ensure_texts(view))
    st.success(f"JSON сохранён: {path}")
if c3.button("Сделать отчёт"):
    path = build_report(view)
    st.success(f"Отчёт сохранён: {path}")
