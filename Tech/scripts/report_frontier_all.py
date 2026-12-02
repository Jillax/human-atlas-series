"""Export every observed institution, audit 72 cohorts, and summarize rank coverage."""
import csv
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from apply_quant_institutions import INST_EN_SHORT, INST_ZH_MAP
from frontier_ranking import cohort_filter
from discover_frontier_scope import OUT

def dump_csv(filename, headers, rows):
    with (OUT/filename).open("w",encoding="utf-8-sig",newline="") as file:
        writer=csv.writer(file)
        writer.writerow(headers)
        writer.writerows(rows)

def number(x):
    return round(x,6) if isinstance(x,float) else x

def region(cc):
    return "中国台湾" if cc=="TW" else cc or ""

EXTRA_DISPLAY_NAMES = {
    "Aristotle University of Thessaloniki": "塞萨洛尼基亚里士多德大学",
    "Changchun University of Science and Technology": "长春理工大学",
    "Guilin University of Electronic Technology": "桂林电子科技大学",
    "Hohai University": "河海大学",
    "Inner Mongolia University of Science and Technology": "内蒙古科技大学",
    "Kyung Hee University": "庆熙大学",
    "Lanzhou Jiaotong University": "兰州交通大学",
    "Nanchang Hangkong University": "南昌航空大学",
    "SRM Institute of Science and Technology": "SRM 科技学院",
    "Sapienza University of Rome": "罗马第一大学",
    "Saveetha University": "萨维塔大学",
    "Shenzhen University": "深圳大学",
    "Southern University of Science and Technology": "南方科技大学",
    "Southwest University of Science and Technology": "西南科技大学",
    "Universitas Ahmad Dahlan": "艾哈迈德·达兰大学",
    "University of California, Santa Cruz": "加州大学圣克鲁兹分校",
    "University of Chinese Academy of Sciences": "中国科学院大学",
    "University of Isfahan": "伊斯法罕大学",
    "Vellore Institute of Technology University": "韦洛尔理工学院",
    "Xiamen University": "厦门大学",
}


def labels(name):
    zh=INST_ZH_MAP.get(name, EXTRA_DISPLAY_NAMES.get(name, ""))
    return INST_EN_SHORT.get(name,name),zh

def main():
    configs=json.loads((OUT/"collection_config.json").read_bytes())
    results=json.loads((OUT/"institution_metrics.json").read_bytes())
    if len(configs)!=72 or set(configs)!=set(results):
        raise ValueError("Expected the 72 canonical fields")
    fields, institutions, lists, references, shortlist = [], [], {}, [], []
    statuses=Counter()
    designs=Counter()
    observed,population=0,0
    dim_names={"quality":"引用质量","frontier":"近期会刊","transfer":"产学合作","top10":"高被引规模"}
    for slug,cfg in configs.items():
        r=results[slug]
        if "institutions" not in r:
            raise ValueError(f"Incomplete field {slug}")
        rows=r["institutions"]
        meta=r["retrieval"]
        if meta["filter"]!=cohort_filter(cfg):
            raise ValueError(f"Query mismatch for {slug}")
        ranked=r["ranking"]
        scores={x["id"]:(i,x["score"]) for i,x in enumerate(ranked,1)}
        for place, entry in enumerate(ranked[:8], 1):
            name_en, name_zh = labels(entry["name"])
            shortlist.append([cfg["index"], cfg["name"], place, name_en, name_zh, region(entry["country"]),
                              number(entry["score"]), number(entry["top10"]), number(entry["frontier"]),
                              number(entry["quality_raw"]), r["quality_metric"], meta["design"],
                              entry["id"], entry["ror"]])
        if len(scores)!=len(ranked) or any(not 0<=x["score"]<=100.000001 for x in ranked):
            raise ValueError(f"Invalid ranking {slug}")
        if any(ranked[i]["score"] < ranked[i+1]["score"] for i in range(len(ranked)-1)):
            raise ValueError(f"Unsorted {slug}")
        diag=r["diagnostics"]
        venue_n=sum(diag["frontier_occurrences"].values())
        top_n=diag["credited_top10_works"]
        for iid,entry in rows.items():
            m=entry["metrics"]
            vol=m["output"]
            if not 0 <= m["top10"] <= vol+1e-7 or not 0 <= m["industry_collab"] <= m["top10"]+1e-7:
                raise ValueError(f"Invalid mass for {slug} {iid}")
            en,zh=labels(entry["name"])
            rank,score=scores.get(iid,(None,None))
            institutions.append([cfg["index"],cfg["name"],iid,entry["ror"],en,zh,region(entry["country"]),
                m["observed_works"],number(m["observed_fractional_output"]),number(vol),number(m["top10"]),
                number(m["top10"]/top_n) if top_n else None,number(m["top10"]/vol),
                number(m["fwci_sum"]/m["fwci_output"]) if m["fwci_output"] else None,number(m["fwci_output"]/vol),
                number(m["frontier"]),number(m["frontier"]/venue_n) if venue_n else None,
                number(m["industry_collab"]) if cfg["paradigm"]=="C" else None,
                rank,number(score),meta["design"]])
        if abs(sum(e["metrics"]["output"] for e in rows.values())-diag["university_share"]*r["paper_count"])>.01:
            raise ValueError(f"University credit does not reconcile for {slug}")
        if len(ranked)>=8:
            status="可比较至少8校"
        elif ranked:
            status=f"可比较{len(ranked)}校"
        elif not r["eligible_count"]:
            status="无高校达门槛"
        else:
            flat="、".join(dim_names[k] for k,b in r["normalization_bounds"].items() if b["p99"]==b["min"])
            status=f"{r['eligible_count']}校达门槛，{flat}无区分度"
        statuses["at_least_8" if len(ranked)>=8 else "fewer_than_8" if ranked else "no_composite"]+=1
        designs[meta["design"]]+=1
        observed+=meta["rows"]
        population+=r["paper_count"]
        ids=[x["id"] for x in ranked[:8]]
        lists[slug]=ids
        top_names="、".join(labels(x["name"])[1] or x["name"] for x in ranked[:3]) or "—"
        design="检索集全量" if meta["design"]=="census" else "按年抽样"
        fields.append([cfg["index"],cfg["name"],slug,design,r["paper_count"],meta["rows"],len(rows),r["eligible_count"],
                       len(ranked),status,round(r["threshold"],3),number(venue_n),r["quality_metric"],top_names])
        references.append(f"| {cfg['index']} | {cfg['name']} | {design} | {r['paper_count']:,} | {meta['rows']:,} | {r['eligible_count']} | {status} |")
    identical=[[a,b] for a,b in combinations(lists,2) if len(lists[a])==len(lists[b])==8 and set(lists[a])==set(lists[b])]
    summary=dict(fields=len(fields),observed_by_field=observed,population_by_field=population,
                 designs=designs,statuses=statuses,institution_field_rows=len(institutions),
                 unique_observed_universities=len({row[2] for row in institutions}),identical_top8_sets=identical)
    (OUT/"audit_summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf8")
    dump_csv("高校核心指标.csv",["页码","领域","OpenAlex机构ID","ROR","英文名或简称","中文名（已核对）","国家或地区（ISO或中国台湾）",
             "实际观测署名篇数","观测分数发文","分数发文量（抽样时为估计）","同领域同年高被引分数篇数","占领域高被引篇数比例","校内高被引比例",
             "有数据论文加权FWCI","FWCI覆盖比例","近期指定会刊分数篇数","近期指定会刊份额","高被引产学合作分数篇数（工程代理）",
             "限定检索范围内名次","综合分（只在同领域比较）","采集设计"],institutions)
    dump_csv("可比高校前列.csv", ["页码","领域","名次","英文名或简称","中文名","国家或地区","综合分","高被引分数发文",
             "指定会刊分数发文","引用质量原值","引用质量口径","采集设计","OpenAlex机构ID","ROR"], shortlist)
    dump_csv("领域覆盖.csv",["页码","领域","标识","采集设计","检索命中","实际观测","观测高校数","达门槛高校数","获得综合分高校数","判定",
             "分数发文门槛","近期指定会刊文献数或估计量","平均质量口径","可打分高校前三"],fields)
    method=f"""# TECH 高校核心量化核查

2021–2025 年共计 {len(fields)} 个领域，逐领域合计命中 {population:,} 条，实际读取 {observed:,} 条主检索文献。跨领域同一论文分别计入各领域。近期会刊另行补抓的记录不计入上述观测数。

{designs['census']} 个领域读取了定义检索集内的全部记录。{designs['year_stratified_sample']} 个领域按出版年抽取，每年最多 400 篇，保存年度总体、样本数及随机种子。所有计数型指标均先分摊作者与多单位署名，再按年度总体除以观测数加权。低于门槛的高校也保留原始指标。

**综合分可比范围。** {statuses['at_least_8']} 个领域至少有八所高校可打分，{statuses['fewer_than_8']} 个领域可比较一至七校，{statuses['no_composite']} 个领域仅报告核心指标。同一领域至少实际观测 15 篇署名论文，且五年分数发文达到 min(50, max(15, 0.005 × 检索总体)) 才进入比较。有分数的领域仍受主题覆盖和抽样波动影响。各页范围和分母不同，分数仅供领域内使用。

**四项指标。** 高被引规模取同年同检索领域前 10%，临界处同引文量分摊，零引用不计入高被引。质量取 FWCI，候选高校中任一所覆盖不足 80% 则全场改用同年高被引比例，按门槛量向候选中位数平滑。即时性取 2023–2025 年指定期刊或主会的分数发文；有独立会刊抓取时按该子集单独计算，不叠加进总发文。工程类转化采用高被引论文中有企业合著的高校份额。专利引用和专利族尚未取得，工程代理仅表示公开科研合作。

**配权。** 基础类按高被引、近期会刊、平均质量分别为 50%、30%、20%。信息类为 35%、40%、25%。工程类为 40%、20%、15%，另加 25% 工程代理。计数指标以达标高校第 99 百分位封顶，取 0.6 次幂缩放。质量在最低值与第 99 百分位之间线性缩放。每个有分数的领域还保存单项权重增加五个百分点后的前八重合数。这项检查只反映权重变化，未衡量抽样误差。

**归属和检索边界。** 统计 OpenAlex 标注为 education 的机构，有 ROR 的按 ROR 去重，无 ROR 的保留 OpenAlex ID。大学系统与联盟的署名份额留在原机构，独立校区各自计分。未明确归属母校的医院、研究所和未识别地址保留各自份额。航发与高铁采用先前核验的主题加题名或摘要检索，其他页采用领域英语题名短语。比如数学只检索数论、代数几何、偏微分方程，不能据此概括世界数学实力。英语措辞、OpenAlex 的机构与文献类型归类以及未进入指定来源的论文均影响结果。视频国家理论份额使用另一统计期和总体，未用于设定高校国别。

[逐校指标](高校核心指标.csv) · [可比高校前列](可比高校前列.csv) · [各领域覆盖明细](领域覆盖.csv) · [每页检索式和会刊 ID](collection_config.json) · [可复算的院校分数和分项](institution_metrics.json)

| 页 | 领域 | 采集方式 | 检索命中 | 实际读取 | 达门槛高校 | 综合分可比范围 |
|---|---|---|---:|---:|---:|---|
"""
    (OUT/"量化核查.md").write_text(method+"\n".join(references)+"\n",encoding="utf8")
    print(json.dumps(summary,ensure_ascii=False))

if __name__=="__main__":
    main()
