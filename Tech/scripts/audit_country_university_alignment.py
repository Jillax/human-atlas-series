"""Compare each historical country leader with current university evidence for the same field."""
import csv
import json
from collections import Counter, defaultdict

from frontier_ranking import measure
from rank_frontier_release import FRAME_DIRS, OUT, ROOT, load_frame


def read(path):
    return json.loads(path.read_bytes())


def contemporary(slug, config, frame, snapshot, country, identities):
    papers, _ = load_frame(FRAME_DIRS[frame], slug, snapshot, defaultdict(set))
    universities, metadata, _ = measure(papers, config, set())
    impact = Counter()
    for iid, values in universities.items():
        cc = metadata[iid]["country_code"]
        if cc:
            identities[iid] = cc
            impact[cc] += values.top10
    total = sum(impact.values())
    if not total or impact[country] <= 0:
        return "无可计份额", None
    place = 1 + sum(v > impact[country] + 1e-9 for v in impact.values())
    return f"第 {place}（{impact[country] / total:.1%}）", place


def main():
    fields = read(ROOT / "web/data/full_60_data.json")["fields"]
    configs = read(OUT / "collection_config.json")
    release = read(OUT / "高校定榜_72领域.json")
    datasets = {frame: read(folder / "institution_metrics.json") for frame, folder in FRAME_DIRS.items()}
    rows = defaultdict(list)
    with (OUT / "高校定榜_逐校与分项.csv").open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            if row["核验名次"]:
                rows[row["页码"]].append(row)

    counts = Counter()
    priority = []
    table = []
    for field in fields:
        slug = field["slug"]
        index = str(field["index"]).zfill(2)
        lead = field["science_top3"][0]
        cc = lead["cc"]
        identities = {}
        for dataset in datasets.values():
            identities.update({iid: info["country"] for iid, info in dataset[slug]["institutions"].items()
                               if info.get("country")})
        notes = []
        positions = []
        if cc != "SU":
            for frame in ("keyword", "topic"):
                label, pos = contemporary(slug, configs[slug], frame, datasets[frame][slug], cc, identities)
                notes.append(label)
                positions.append(pos)
        else:
            notes = ["—", "—"]
        identities.update({r["id"]: r["country"] for r in release[slug]["top8"]})
        ordered = sorted(rows[index], key=lambda r: int(r["核验名次"]))
        assert len(ordered) == release[slug]["eligible_count"], slug
        assert all(r["OpenAlex ID"] in identities for r in ordered), slug
        best = next((r for r in ordered if identities[r["OpenAlex ID"]] == cc), None)
        place = int(best["核验名次"]) if best else None
        visible = next((r["rank"] for r in release[slug]["top8"] if r["country"] == cc), None)
        assert visible == (place if place and place <= 8 else None), slug
        category = ("历史实体" if cc == "SU" else "无达标高校" if not place else
                    "前三" if place <= 3 else "第四至八" if place <= 8 else "前八之外")
        counts[category] += 1
        if positions == [1, 1] and (not place or place > 3):
            priority.append(field["name_zh"])
        name = best["中文名"] or best["英文名"] if best else "—"
        table.append(f"| {index} | {field['name_zh']} | {lead['name_zh']} {lead['share']:.1f}% | "
                     f"{name} | {place or '—'} | {category} | {notes[0]} | {notes[1]} |")
    assert len(table) == sum(counts.values()) == 72
    heading = [
        "# 72 个领域的国家理论第一与高校榜对照", "",
        "国家栏采用视频现行的 1950–2024 年理论份额。项目对部分领域设置了苏联历史份额下限。"
        "高校名次取自 2021–2025 年达标高校的全表，包括第八名之后的候选。",
        "", "末两列重新计算同一五年内各国高校的高被引产出。依次使用题名专题样本和不限会刊的主题样本，"
        "每组按领域、发表年份切分前 10%，按作者与署名机构分摊，并使用抽样权重。分母为该组国家或地区已知的高校高被引分数产出。"
        "此处计入所有观测高校，包括单校证据尚不足以定名次的机构。两个样本分别计算，同一论文不会跨样本相加。",
        "", "现存国家或地区的最高高校进入前三的有 {} 页，第四至第八有 {} 页，排在前八之外有 {} 页，"
        "没有高校达到门槛有 {} 页。另有 {} 页历史第一为苏联。".format(
            *(counts[k] for k in ("前三","第四至八","前八之外","无达标高校","历史实体"))),
        "", "两套近五年样本均居高被引产出第一、但单校未进前三的领域：" + ("、".join(priority) or "无") + "。"
        "这类差异可以由多所学校分摊贡献或综合指标不同产生，仍需逐校核查才能归因。",
        "", "| 页 | 领域 | 历史理论第一 | 该国最高达标高校 | 校名次 | 对照 | 近五年题名组国家高被引位次 | 近五年主题组国家高被引位次 |",
        "|---:|---|---|---|---:|---|---|---|",
    ]
    (OUT / "国家理论第一与高校名次对照.md").write_text("\n".join(heading + table) + "\n", encoding="utf-8")
    print(dict(counts))


if __name__ == "__main__":
    main()
