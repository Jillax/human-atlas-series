"""Verify the published 72-page data against frozen ranking and bibliographic inputs."""
import json
from itertools import combinations
from pathlib import Path

from apply_quant_institutions import MERGE_ALIAS, institution_matcher
from institution_composite import CACHE, QUERIES
from frontier_release_data import HISTORY_RANK_FILE, RANK_FILE as CURRENT_RANKS, field_payload, load_release
from review_institution_evidence import review

ROOT = Path(__file__).resolve().parents[1]
RANKS = CACHE.parent
read = lambda p: json.loads(p.read_bytes())


def main():
    if HISTORY_RANK_FILE.exists():
        from history_university_inputs import OUT

        if OUT.exists():
            from verify_university_history import verify
            verify()
        else:
            fields = read(ROOT / "web/data/full_60_data.json")["fields"]
            rankings = load_release(fields)
            for field in fields:
                expected = field_payload(rankings[field["slug"]])
                assert all(field[key] == value for key, value in expected.items()), field["slug"]
            print(f"Verified {len(fields)} fields against the published historical rankings snapshot.")
        return
    if CURRENT_RANKS.exists():
        from verify_frontier_release import verify
        verify()
        return
    data = read(ROOT/"web/data/full_60_data.json")["fields"]
    rankings = read(RANKS/"quant_top8_all72.json")
    meta = read(RANKS/"openalex_inst_meta.json")
    extra = read(RANKS/"review_extra_institutions.json")
    reference = meta | extra
    match = institution_matcher(meta)
    summary = []
    details = []
    names_by_field = {}
    taiwan = []
    comparison = []
    anomalies = []
    for field in data:
        slug = field["slug"]
        obj = rankings[slug]
        rows = obj["top8"]
        labels = [r["label"] for r in rows]
        assert len(rows)==len(set(labels))==8
        assert labels==field["science_hubs"]
        assert field["science_ranking"]["ranks"]==[r["rank"] for r in rows]
        base_weight = float(obj["method"].split("基础样本权重 ")[-1].strip("%"))/100
        support, _, _ = review(slug,match)
        openalex = read(RANKS/"review_openalex"/f"{slug}.json")
        indexed = {g["key"].split("/")[-1]:g["count"] for g in openalex["groups"]}
        assert openalex["count"] > 0 and indexed
        comparison.append(f"|{field['index']} {field['name_zh']}|{' / '.join(openalex['terms'])}|{openalex['count']}|{len(indexed)}|")
        overlapping = 0
        names = {(r["raw_name"],r["cc"]) for r in rows}
        assert len(names)==8
        names_by_field[slug]=names
        previous = None
        details.extend(["",f"### {field['index']} {field['name_zh']}","",
                        "|名次|机构|专题计分 DOI|复核 DOI|署名与题名示例|","|---:|---|---:|---:|---|"])
        for i,r in enumerate(rows,1):
            idx = r["source_id"]
            if idx not in meta:
                idx = next(k for k,m in meta.items() if m["display_name"]==r["raw_name"] and m["country_code"]==r["cc"])
            assert meta[idx]["country_code"] == r["cc"]
            overlapping += idx in indexed
            papers = support[idx]
            assert len(papers)==r["verification_count"] and len(papers)>=2
            for item in r["verification"]:
                assert item == papers[item["doi"]]
                if item["source"] == "OpenAlex 机构标识":
                    assert item["institution_id"] == idx
                else:
                    assert idx in match(item["affiliation"])
            ev = r["evidence"]
            expected = 100*(base_weight*ev["base"]+(1-base_weight)*(.65*ev["output"]+.35*ev["impact"]))
            assert abs(expected-r["score"])<.0002
            if previous!=r["score"]:
                assert previous is None or previous>r["score"]
                rank=i
            assert r["rank"]==rank
            previous=r["score"]
            parent = MERGE_ALIAS.get(r["raw_name"])
            assert parent==r["raw_name"] or (parent,r["cc"]) not in names
            if r["cc"]=="TW":
                assert r["label"].startswith("中国台湾 · ")
                taiwan.append((field["index"],r["label"]))
            refs = "；".join(f"[{p['title'].replace('|','/')}](https://doi.org/{p['doi']})" for p in r["verification"][:2])
            details.append(f"|{rank}|{r['label']}|{ev['matched_dois']}|{len(papers)}|{refs}|")
        lead = field["science_top3"][0]
        lead_count = sum(r["cc"]==lead["cc"] for r in rows)
        if not lead_count:
            leading_groups = [g["count"] for g in openalex["groups"]
                              if reference.get(g["key"].split("/")[-1],{}).get("country_code") == lead["cc"]]
            strongest = max(leading_groups, default=0)
            anomalies.append(f"|{field['index']} {field['name_zh']}|{lead['name_zh']} {lead['share']}%|{strongest or '未进返回分组'}|{overlapping}/8|"
                             f"{' / '.join(openalex['terms'])}|")
        countries = len({r["cc"] for r in rows})
        zero = sum(not r["evidence"]["matched_dois"] for r in rows)
        summary.append(f"|{field['index']} {field['name_zh']}|{lead['name_zh']} {lead['share']}%|{lead_count}/8|{countries}|{min(r['verification_count'] for r in rows)}|{zero}|{obj['sensitivity_overlap']}/8|")
    assert len(data)==len(rankings)==len(summary)==len(comparison)==72
    assert len({frozenset(names) for names in names_by_field.values()}) == 72
    overlaps=[(a,b,len(x&y)) for (a,x),(b,y) in combinations(names_by_field.items(),2) if len(x&y)>=6]
    lines=["# 72 个领域院校榜逐席复核","",
           "核对网页实际载入的 576 个席位。每席重算加权分、名次与并列，核对独立 DOI、署名和机构归属；逐页比较国家历史科学份额与入榜院所。国家对比用于指出差异，不给机构分配国家配额。复核论文属于同一数据库的不同记录，不等于独立数据库；OpenAlex 聚合历史样本缺 DOI，无法逐篇排除与它的重复。",
           "", "“专题零篇”指该席在原 Crossref 相关性计分样本中为零：基础分可支持其上榜，另取文献须通过署名复核。“敏感性”指按审计表调整权重后的前八重合数。署名证明参与了相关研究，不能直接证明绝对名次。",
           "", "|页与领域|理论第一及份额|该地区占席|入榜地区数|单席最少复核 DOI|专题零篇席位|敏感性|","|---|---|---:|---:|---:|---:|---:|",*summary,
           "", "## 国家理论第一与院校入席的差异", "",
           "以下页的理论第一地区在院校榜占零席。复核检索分别按所列主题词，在 OpenAlex 对 2016–2025 年未撤稿期刊论文按机构分组。专题检索题名、时间和作者机构分组与国家理论指标的输入不同。专题查询有 100 个分组的返回上限。该地区最高计数只用于检查能否找到对应机构，不能据此反推唯一合理名次。表中的入榜机构重合指项目榜与 OpenAlex 返回分组相交。", "",
           "|页与领域|理论第一及份额|该地区最高机构篇数|本榜与 OpenAlex 分组重合|OpenAlex 复核词|","|---|---|---:|---:|---|",*anomalies,
           "", "## 72 页 OpenAlex 复核检索", "",
           "|页与领域|实际检索词|专题论文|返回机构分组|","|---|---|---:|---:|",*comparison,
           "", "## 名单重合", "", *[f"- {a} / {b}：{n}/8" for a,b,n in overlaps],
           "", "## 中国台湾院校出现位置", "", *[f"- 第 {idx} 页：{label}" for idx,label in taiwan],
           "", "## 全部席位与可打开的文献", "", *details]
    (ROOT/"院校榜逐席复核.md").write_text("\n".join(lines)+"\n","utf8")
    print(f"{len(data)} fields, {sum(len(v) for v in names_by_field.values())} seats, {len(taiwan)} TW entries; overlap {overlaps}")


if __name__ == "__main__":
    main()

