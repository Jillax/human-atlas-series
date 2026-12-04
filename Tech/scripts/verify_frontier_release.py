"""Verify the 576 visible seats against the frozen bylines and the ranking file."""
import csv
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path

from frontier_release_data import RANK_FILE, field_payload, load_release
from rank_frontier_release import FRAME_DIRS, FRAME_NAMES, ROOT, OUT, original_by_title, reconcile_byline
from frontier_ranking import UNIVERSITY_SYSTEM_IDS, author_credit, identity_map, short_id


def read(path):
    return json.loads(path.read_bytes())


def supports(slug, selected):
    records = defaultdict(dict)
    for folder in FRAME_DIRS.values():
        main = folder / "snapshots" / f"{slug}.jsonl.gz"
        if not main.exists():
            continue
        works = [json.loads(line) for line in gzip.decompress(main.read_bytes()).splitlines()]
        recent = folder / "recent_venues" / f"{slug}.json.gz"
        if recent.exists():
            extra = json.loads(gzip.decompress(recent.read_bytes()))
            works.extend(extra["works"])
        works = [reconcile_byline(work) for work in works if original_by_title(work)]
        lookup, aliases = identity_map(works, {})
        for work in works:
            credit, _, _ = author_credit(work, lookup, aliases)
            for iid in credit:
                key = lookup[iid].get("ror") or iid
                if key in selected:
                    records[key][short_id(work["id"])] = work["publication_year"]
    return records


def verify():
    data = read(ROOT / "web" / "data" / "full_60_data.json")["fields"]
    rankings = load_release(data, path=RANK_FILE)
    assert len(data) == len(rankings) == 72
    ordered = defaultdict(list)
    with (OUT/"高校定榜_逐校与分项.csv").open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            valid = (int(row["五年发文量已证下限"]) >= 20 and int(row["实际署名论文数"]) >= 8
                     and len(row["实际署名年份"].split()) >= 3)
            assert valid == (row["具备名次证据"] == "是")
            if valid:
                ordered[row["领域"]].append((int(row["核验名次"]), row["OpenAlex ID"], float(row["综合分"])))
    visible = []
    country_audit = []
    details = []
    for field in data:
        slug = field["slug"]
        model = rankings[slug]
        final = field_payload(model)
        assert final == {k:field[k] for k in final}, (slug, "Published data differs")
        assert field["science_ranking"]["ranks"] == list(range(1, 9))
        assert set(model["sources"]) == set(FRAME_DIRS), (slug, "Missing evidence frame")
        source_papers = supports(slug, {row["key"] for row in model["top8"]})
        all_ranked = sorted(ordered[model["name"]])
        assert len(all_ranked) == model["eligible_count"]
        assert [a[0] for a in all_ranked] == list(range(1,len(all_ranked)+1))
        assert all(a[2] >= b[2] for a,b in zip(all_ranked,all_ranked[1:]))
        assert [a[1] for a in all_ranked[:8]] == [r["id"] for r in model["top8"]]
        aggregate = Counter()
        for folder, scope in model["count_sources"].items():
            frozen = read((OUT / ("topic_core/global_checks" if folder == "global_checks" else folder)) / f"{slug}.json")
            assert frozen["filter"] == scope
            for group in frozen["groups"]:
                iid = short_id(group["key"])
                aggregate[iid] = max(aggregate[iid], group["count"])
        assert len(model["year_sensitivity"]) == 5 and len(model["frame_sensitivity"]) == 2
        counts = Counter(row["country"] for row in model["top8"])
        lead = field["science_top3"][0]
        if not counts[lead["cc"]]:
            country_audit.append((field["index"], field["name_zh"], lead["name_zh"], lead["share"]))
        details.extend(["", f"### {field['index']} {field['name_zh']}", "",
                        "| 名次 | 高校 | 综合分 | 逐篇署名 | 发文量下限 | 情景名次范围 | 论文举例 |",
                        "|---:|---|---:|---:|---:|---|---|"])
        prev = 100.0
        for row in model["top8"]:
            iid, key = row["id"], row["key"]
            assert iid not in UNIVERSITY_SYSTEM_IDS and row["comparable"]
            assert row["en"] and row["zh"], (slug, row["name"], "Missing bilingual display name")
            if row["country"] == "TW":
                assert row["label"].startswith("中国台湾 · ") and " (" not in row["label"]
            observed = source_papers[key]
            assert len(observed) == row["records"] >= 8 and sorted(set(observed.values())) == row["years"]
            assert len(row["years"]) >= 3
            assert row["topic_group_count"] == aggregate[iid]
            assert row["publication_lower_bound"] == max(len(observed), aggregate[iid]) >= 20
            lo, hi = row["scenario_rank_range"]
            assert 1 <= lo <= row["rank"] <= hi <= len(all_ranked)
            assert max(row["byline_counts"].values()) <= len(observed) <= sum(row["byline_counts"].values())
            recalculated = sum(value * row["components"][part]
                                                       for part, value in model["score_weights"].items())
            assert 0 <= row["score"] <= prev and abs(row["score"]-recalculated) < 1e-8
            prev = row["score"]
            refs = []
            for proof in row["proof"]:
                wid = proof["work_id"]
                assert observed.get(wid) == proof["year"], (slug, iid, wid)
                title = proof["title"].replace("|", "／").replace("[", "［").replace("]", "］")
                refs.append(f"[{title}](https://openalex.org/{wid})")
            assert len(refs) == len({p["work_id"] for p in row["proof"]}) == 3
            visible.append((field["index"], field["name_zh"], row["rank"], row["en"], row["zh"],
                            row["region"], round(row["score"], 4), row["records"],
                            row["publication_lower_bound"], lo, hi, row["id"], row["ror"], " ".join(p["work_id"] for p in row["proof"])))
            details.append(f"| {row['rank']} | {row['en']} {row['zh']} · {row['region']} | "
                           f"{row['score']:.2f} | {row['records']} | {row['publication_lower_bound']} | {lo}–{hi} | {' · '.join(refs)} |")
    assert len(visible) == 576
    with (OUT/"高校定榜_576席.csv").open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["页码","领域","名次","英文名","中文名","国家或地区","综合分","独立署名论文",
                         "五年发文量已证下限","情景最好名次","情景最末名次","OpenAlex ID","ROR","论文示例 OpenAlex ID"])
        writer.writerows(visible)
    lines = ["# TECH 高校定榜逐席核验", "",
             "72 页共 576 席均核对了综合分、排序、身份和本领域署名。每席列出三篇来自固定快照的论文。国家理论份额与高校分数使用不同时间和分母。", "",
             "## 理论第一地区在高校前八占零席的页面", "",
             "| 页 | 领域 | 地图理论第一 | 地图理论份额 |", "|---|---|---|---:|"]
    lines.extend(f"| {page} | {name} | {country} | {share}% |" for page, name, country, share in country_audit)
    lines.extend(["", "## 全部 576 席", ""] + details)
    (OUT/"高校定榜_逐席核验.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    print(f"{len(rankings)} fields, {len(visible)} verified seats, {sum(r[5]=='中国台湾' for r in visible)} TW seats",
          f"{len(country_audit)} historical-leader omissions")


if __name__ == "__main__":
    verify()

