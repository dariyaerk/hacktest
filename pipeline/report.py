from collections import Counter
from pathlib import Path

def build_report(objs: list[dict]) -> str:
    total = len(objs)
    hot = sum(1 for o in objs if o.get("priority_tier")=="hot")
    segs = Counter(o.get("segment") for o in objs)
    top = sorted(objs, key=lambda x: x.get("priority_score") or 0, reverse=True)[:10]
    lines = [
        f"# Ежедневный отчёт",
        f"- Всего объектов: **{total}**",
        f"- Горячих лидов: **{hot}**",
        "## По сегментам:",
    ]
    for s,c in segs.items():
        lines.append(f"- {s}: {c}")
    lines.append("## Top-10 горячих лидов:")
    for o in top:
        lines.append(f"- {o.get('name')} ({o.get('region')}), score {o.get('priority_score')} — {o.get('priority_tier')}")
    text = "\n".join(lines)
    path = Path("data/out/report.md"); path.write_text(text, encoding="utf-8")
    return str(path)
