import pathlib, time, json

OUT_DIR = pathlib.Path("data/out")
OUT_DIR.mkdir(parents=True, exist_ok=True)

def reason(o: dict) -> str:
    bits = []
    if (o.get("photos_count") or 0) >= 5:
        bits.append("много фото")
    if o.get("website"):
        bits.append("есть сайт")
    if (o.get("rating_count") or 0) > 0:
        bits.append("есть отзывы")
    bits.append(f"сегмент: {o.get('segment')}")
    return ", ".join(bits)

def build_report(objs: list[dict]) -> str:
    """
    Формирует markdown-отчёт с общей статистикой, топ-10 лидами
    и кратким описанием по каждому сегменту.
    """
    if not objs:
        path = OUT_DIR / f"report_{int(time.time())}.md"
        path.write_text("Нет данных для отчёта.", encoding="utf-8")
        return str(path)

    # — создаём список строк для отчёта
    lines: list[str] = []

    lines.append(f"# Автоматический отчёт mytravel.kz\n")
    lines.append(f"Всего объектов: **{len(objs)}**\n")

    # разбивка по приоритетам
    tier_stats = {}
    for o in objs:
        tier = o.get("priority_tier", "unknown")
        tier_stats[tier] = tier_stats.get(tier, 0) + 1
    lines.append("## Распределение по приоритетам:")
    for k, v in tier_stats.items():
        lines.append(f"- {k}: {v}")

    # топ-10 лидов
    sorted_objs = sorted(
        objs, key=lambda x: x.get("priority_score", 0), reverse=True
    )
    top = sorted_objs[:10]
    lines.append("\n## Top-10 горячих лидов:")
    for o in top:
        lines.append(
            f"- **{o.get('name','')}** ({o.get('region')}) — score {o.get('priority_score')} — {reason(o)}"
        )

    # статистика по сегментам
    seg_stats = {}
    for o in objs:
        seg = o.get("segment", "unknown")
        seg_stats[seg] = seg_stats.get(seg, 0) + 1
    lines.append("\n## Распределение по сегментам:")
    for k, v in seg_stats.items():
        lines.append(f"- {k}: {v}")

    # сохраняем в markdown-файл
    path = OUT_DIR / f"report_{int(time.time())}.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path)
