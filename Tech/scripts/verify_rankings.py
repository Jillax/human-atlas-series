"""Verify the published 72-page data against frozen ranking and bibliographic inputs."""
import json
from itertools import combinations
from pathlib import Path

from apply_quant_institutions import MERGE_ALIAS, institution_matcher
from institution_composite import CACHE, QUERIES
from review_institution_evidence import review

ROOT = Path(__file__).resolve().parents[1]
RANKS = CACHE.parent
read = lambda p: json.loads(p.read_bytes())


def main():
    data = read(ROOT/"web/data/full_60_data.json")["fields"]
    rankings = read(RANKS/"quant_top8_all72.json")
    meta = read(RANKS/"openalex_inst_meta.json")
    match = institution_matcher(meta)
    summary = []
    details = []
    names_by_field = {}
    taiwan = []
    for field in data:
        slug = field["slug"]
        obj = rankings[slug]
        rows = obj["top8"]
        labels = [r["label"] for r in rows]
        assert len(rows)==len(set(labels))==8
        assert labels==field["science_hubs"]
        assert field["science_ranking"]["ranks"]==[r["rank"] for r in rows]
        base_weight = float(obj["method"].split("基础样本权重 ")[-1].strip("%"))/100
        methods = review(slug,match)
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
            papers = methods[0][idx]
            assert len(papers)==r["verification_count"] and len(papers)>=2
            for item in r["verification"]:
                assert item["doi"] in papers and idx in match(item["affiliation"])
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
        countries = len({r["cc"] for r in rows})
        zero = sum(not r["evidence"]["matched_dois"] for r in rows)
        summary.append(f"|{field['index']} {field['name_zh']}|{lead['name_zh']} {lead['share']}%|{lead_count}/8|{countries}|{min(r['verification_count'] for r in rows)}|{zero}|{obj['sensitivity_overlap']}/8|")
    assert len(data)==len(rankings)==len(summary)==72
    overlaps=[(a,b,len(x&y)) for (a,x),(b,y) in combinations(names_by_field.items(),2) if len(x&y)>=6]
    lines=["# 72 个领域院校榜逐席复核","",
           "核对网页实际载入的 576 个席位。每席重算加权分、名次与并列，核对独立 DOI、署名和机构归属；逐页比较国家历史科学份额与入榜院所。国家对比用于指出差异，不给机构分配国家配额。复核论文属于同一数据库的不同记录，不等于独立数据库；OpenAlex 聚合历史样本缺 DOI，无法逐篇排除与它的重复。",
           "", "“专题零篇”指该席在原 Crossref 相关性计分样本中为零：基础分可支持其上榜，另取文献须通过署名复核。“敏感性”指按审计表调整权重后的前八重合数。署名证明参与了相关研究，不能直接证明绝对名次。",
           "", "|页与领域|理论第一及份额|该地区占席|入榜地区数|单席最少复核 DOI|专题零篇席位|敏感性|","|---|---|---:|---:|---:|---:|---:|",*summary,
           "", "## 名单重合", "", *[f"- {a} / {b}：{n}/8" for a,b,n in overlaps],
           "", "## 中国台湾院校出现位置", "", *[f"- 第 {idx} 页：{label}" for idx,label in taiwan],
           "", "## 全部席位与可打开的文献", "", *details]
    (ROOT/"院校榜逐席复核.md").write_text("\n".join(lines)+"\n","utf8")
    print(f"{len(data)} fields, {sum(len(v) for v in names_by_field.values())} seats, {len(taiwan)} TW entries; overlap {overlaps}")


if __name__ == "__main__":
    main()

