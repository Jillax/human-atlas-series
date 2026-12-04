"""Load the frozen university rankings into the published field data."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RANK_FILE = ROOT / "scripts" / "cache_rankings" / "frontier_top8_all72.json"


HISTORY_RANK_FILE = RANK_FILE.with_name("history_top8_all72.json")


def load_release(fields, path=None):
    path = path or (HISTORY_RANK_FILE if HISTORY_RANK_FILE.exists() else RANK_FILE)
    if not path.exists():
        return {}
    rankings = json.loads(path.read_bytes())
    if set(rankings) != {field["slug"] for field in fields}:
        raise ValueError("Expected university rankings for all 72 fields")
    for slug, item in rankings.items():
        rows = item["top8"]
        if len(rows) != 8 or len({row["key"] for row in rows}) != 8:
            raise ValueError(f"{slug}: incomplete university rankings")
    return rankings


def field_payload(item):
    rows = item["top8"]
    if item.get("periods"):
        cutoff = item["periods"][-1][-1]
        low_overlap = min(sum(r["variant_ranks"][i] <= 8 for r in rows) for i in range(3))
        last = item["last_2026"]
        sample = f"2026 样本最晚 {last}" if last else "本领域 2026 样本暂无符合检索的记录"
        return {
            "science_hubs": [row["label"] for row in rows],
            "science_ranking": {
                "hint": "1950–2026 · 按综合实力排序",
                "method": f"1950–{cutoff} · 多年代科研积累与近年表现 · {sample} · 调权前八最少保留 {low_overlap}/8 · 达标高校 {item['eligible']} 所",
                "ranks": [row["rank"] for row in rows],
                "source": "university-history-1950-2026",
            },
        }
    sensitivity = min(item["sensitivity"].values())
    basis = "OpenAlex 2021–2025 · 作者级分数计数 · 五年发文量下限20篇"
    years = min(item["year_sensitivity"].values())
    scopes = min(item["frame_sensitivity"].values())
    notes = []
    if item["eligible_count"] <= 9:
        notes.append("候选数量接近榜单席数")
    if scopes <= 2:
        notes.append("名次对检索范围敏感")
    coverage = {
        "polar-water": "题名组明显偏向水资源，极地研究在主题会刊组覆盖较多",
        "livestock-aquaculture": "题名组明显偏向水产养殖，畜牧育种的覆盖有限",
    }
    if item["slug"] in coverage:
        notes.append(coverage[item["slug"]])
    metrics = [item["venue_method"], item["transfer_method"]]
    description = " · ".join(metric for metric in metrics if metric)
    return {
        "science_hubs": [row["label"] for row in rows],
        "science_ranking": {
            "hint": "按综合实力排序",
            "method": f"{basis} · {description} · 前八最少重合：调权 {sensitivity}/8、逐年剔除 {years}/8、改变检索 {scopes}/8 · 达门槛高校 {item['eligible_count']} 所" + "".join(" · " + note for note in notes),
            "ranks": [row["rank"] for row in rows],
            "source": "frontier-2021-2025",
        },
    }


def patch_web_data():
    path = ROOT / "web" / "data" / "full_60_data.json"
    data = json.loads(path.read_bytes())
    rankings = load_release(data["fields"])
    if not rankings:
        raise FileNotFoundError(RANK_FILE)
    for field in data["fields"]:
        field.update(field_payload(rankings[field["slug"]]))
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
    tmp.replace(path)
    print(f"{len(rankings)} fields updated")


if __name__ == "__main__":
    patch_web_data()

