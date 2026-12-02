"""Report how institution results change with the OpenAlex coverage definition."""
import csv
import json
from collections import Counter

from report_frontier_all import labels
from validate_frontier_topics import CORE, OUT


def read(path):
    return json.loads(path.read_bytes())


def institution_name(entry):
    return labels(entry["name"])[1] or entry["name"]


def names(rows):
    return "、".join(institution_name(row) for row in rows)


def omitted_top_groups(main, validation):
    """Find high full-count groups absent from the main top eight."""
    return [group for group in validation["groups"][:12]
            if group["key"].rsplit("/", 1)[-1] in main["institutions"]
            and group["key"].rsplit("/", 1)[-1] not in {x["id"] for x in main["ranking"][:8]}]


def compare():
    main = read(OUT / "institution_metrics.json")
    topic = read(CORE / "institution_metrics.json")
    config = read(OUT / "collection_config.json")
    references = read(CORE / "collection_config.json")
    if not len(config) == 72 or set(main) != set(config) or set(topic) != set(config):
        raise ValueError("Expected the same canonical 72 fields in both runs")
    rows = []
    markdown = []
    comparable = Counter()
    total_core = 0
    scope_overlap = []
    for slug, spec in config.items():
        primary = main[slug]
        secondary = topic[slug]
        aggregate_file = CORE / "global_checks" / f"{slug}.json"
        aggregate = read(aggregate_file) if aggregate_file.exists() else None
        a = primary["ranking"][:8]
        b = secondary.get("ranking", [])[:8]
        overlap = len({x["id"] for x in a} & {x["id"] for x in b})
        if len(a) == len(b) == 8:
            comparable["both_top8"] += 1
            scope_overlap.append(overlap)
        elif a and b:
            comparable["both_shortlists"] += 1
        else:
            comparable["insufficient_rank_lists"] += 1
        if aggregate is not None:
            comparable["aggregate_available"] += 1
        if "retrieval" in secondary:
            comparable["topic_available"] += 1
        total_core += secondary.get("observed_paper_count", 0)
        lead_discrepancies = omitted_top_groups(primary, aggregate) if aggregate else []
        same_region = a[0]["country"] if len(a) == 8 and len({x["country"] for x in a}) == 1 else None
        if same_region:
            comparable["single_region_main_top8"] += 1
        countries = Counter(("中国台湾" if x["country"] == "TW" else x["country"] or "待核") for x in a)
        breakdown = "、".join(f"{cc} {n}" for cc, n in countries.items())
        topic_def = references[slug]
        labels = "、".join(topic_def.get("topic_labels", [])) or f'{topic_def.get("topic_level")}/{topic_def.get("topic_value")}'
        aggregate_heads = "、".join(f"{x['key_display_name']} {x['count']}" for x in (aggregate or {}).get("groups", [])[:8])
        rows.append([
            spec["index"], spec["name"], slug, primary["paper_count"], primary["observed_paper_count"],
            primary["eligible_count"], len(a), names(a), breakdown, labels,
            secondary.get("paper_count"), secondary.get("observed_paper_count"), secondary.get("eligible_count"),
            len(b), names(b), overlap if a and b else None, (aggregate or {}).get("count"),
            aggregate_heads, "、".join(f"{x['key_display_name']} {x['count']}" for x in lead_discrepancies),
            round(primary["diagnostics"]["unidentified_share"], 6),
        ])
        markdown.append(
            f"| {spec['index']} | {spec['name']} | {len(a)} | {secondary.get('observed_paper_count', '—')} | "
            f"{len(b)} | {str(overlap) if a and b else '—'} | {breakdown or '—'} |"
        )
    with (OUT / "主题与榜单交叉核查.csv").open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out)
        writer.writerow([
            "页码", "领域", "标识", "主检索命中", "主检索观测", "主检索达门槛", "主检索排位数（最多8）",
            "主检索前列高校", "主检索前列国家或地区", "主题对照范围", "主题加会刊命中", "主题加会刊观测",
            "主题加会刊达门槛", "主题加会刊排位数（最多8）", "主题加会刊前列高校", "两组排名交集",
            "纯主题高被引总命中", "纯主题高被引机构前八（全计数）", "纯主题全计数靠前而未入主榜高校",
            "主检索未解析署名分数比例",
        ])
        writer.writerows(rows)
    by_slug = {row[2]: row for row in rows}
    aero = by_slug["aero-engines"]
    rail = by_slug["high-speed-rail"]
    packaging = by_slug["packaging-power-semi"]
    math = by_slug["mathematics"]
    counts = dict(comparable, topic_observed=total_core, overlap_when_both_top8=scope_overlap)
    (OUT / "topic_audit_summary.json").write_text(json.dumps(counts, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    description = f"""# TECH 高校量化主题交叉核查

逐页进行了两种对照。已取得 {comparable['aggregate_available']} 页纯主题高被引机构分组，以及 {comparable['topic_available']} 页主题与指定会刊交集的逐篇数据，共观测 {total_core:,} 条领域内记录。纯主题分组采用 OpenAlex 的引用归一化前 10% 标记，参与机构按全计数统计，包含科研院所和企业。主题与会刊交集采用相同的作者级分数计数和综合分公式。两种对照均用于检查检索范围对结论的影响。

两种逐篇口径均有足够数据比较前八的领域共 {comparable['both_top8']} 个。两组前八重合 {min(scope_overlap, default=0)} 至 {max(scope_overlap, default=0)} 所。每页的两组入榜名单和交集收录在明细中。主题聚类和指定会刊本身也可能漏掉重要方向，同属 OpenAlex 的检索口径对照无法衡量数据库外的遗漏。

- **航发与燃气轮机。** 主检索实际读取 {aero[4]:,} 篇，高校前八国别为 {aero[8]}。牛津大学列第六。主题全计数的靠前机构为 {aero[17]}。这一统计覆盖公开论文，排序容易受涡轮机械子题、非高校研究和工程成果披露差异影响。地图理论份额来自另一时间窗和国家分母，不能从地图份额直接推导这张五年高校榜。
- **高铁。** 主检索实际读取 {rail[4]:,} 篇，达门槛八校均为中国高校。纯主题全计数榜亦出现塔什干国立交通大学。两组口径都体现中国高校在所取论文中的集中度，范围分别是高速铁路相关主题和更广的铁路工程与动力学。
- **先进封装与功率半导体。** 主检索 {packaging[4]:,} 篇，只有 {packaging[5]} 校可比。纯主题对照出现奥本大学、弗吉尼亚理工大学和代尔夫特理工大学等。现有主题映射覆盖封装与焊接和碳化硅，功率器件与先进封装仍需各自更完整的子主题范围。
- **数学。** 主检索限定数论、代数几何、偏微分方程题名短语，纯主题对照以 OpenAlex 数学学科为范围，匹配高被引记录 {math[16] or 0:,} 条。学科分类中还需排查统计和医学交叉文献。三组题名检索的数据只支持其覆盖的子方向。

[OpenAlex 查询说明](https://help.openalex.org/api/) · [交叉核查明细](主题与榜单交叉核查.csv) · [主检索指标说明](量化核查.md) · [主题和会刊范围](topic_core/collection_config.json)

| 页 | 领域 | 主检索前列数 | 主题会刊实际观测 | 主题会刊前列数 | 两组交集 | 主检索前列国别 |
|---|---|---:|---:|---:|---:|---|
"""
    (OUT / "主题与榜单交叉核查.md").write_text(description + "\n".join(markdown) + "\n", encoding="utf8")
    print(json.dumps(counts, ensure_ascii=False))


if __name__ == "__main__":
    compare()
