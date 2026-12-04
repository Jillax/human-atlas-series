"""Verify all visible university ranks and write a reproducible historical audit."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from urllib.parse import quote

from fetch_history_venues import jobs as journal_jobs
from fetch_university_history import jobs as title_jobs
from frontier_release_data import field_payload, load_release
from history_university_inputs import CUTOFF, OUT, ROOT, read, save, scopes
from rank_university_history import TITLE_ALIASES, Identities, compile_field


def proof_link(proof):
    text = proof["title"].replace("[","［").replace("]","］").replace("|","／")
    url = ("https://doi.org/" + quote(proof["doi"], safe="/:") if proof["doi"] else
           "https://explore.openaire.eu/search/result?pid=" + quote(proof["id"], safe=""))
    return f'{proof["date"][:4]} [{text}]({url})'


def verify():
    fields = read(ROOT/"web/data/full_60_data.json")["fields"]
    ranks = load_release(fields)
    branches = scopes()
    titles, venues = defaultdict(list), defaultdict(list)
    for job in title_jobs():
        titles[job[0].parent.name].append(job)
    for job in journal_jobs():
        venues[job[0]].append(job)
    identity = Identities()
    rejected_examples = {
        "cnc-machine-tools": {"10.1021/acs.est.1c01339"},
        "mathematics": {"10.1016/j.neuroimage.2004.07.051", "10.1038/nature05874"},
        "hpc": {"10.1037/0033-295x.97.3.332"},
    }
    counters = Counter()
    overview, details = [], []
    comparison = []
    summaries = {}
    for field in fields:
        slug = field["slug"]
        model = ranks[slug]
        live = compile_field(slug,branches[slug],titles[slug],identity,venues[slug])
        live.pop("rows")
        for row in live["top8"]:
            works = row.pop("seat_works")
            assert len(set(works)) == row["papers"] >= 8 and len(row["years"]) >= 3
            assert not rejected_examples.get(slug, set()).intersection(works), (slug, row["name"])
            assert all(p["key"] in works for p in row["proof"])
            assert identity.canonical(row["ror"]) == row["ror"]
            assert row["zh"] and row["en"]
            if row["country"] == "TW":
                assert row["region"] == "中国台湾" and row["label"].startswith("中国台湾 · ")
                counters["台湾席位"] += 1
        assert json.loads(json.dumps(live)) == model, slug
        expected = field_payload(model)
        assert all(field[k] == value for k,value in expected.items()), slug
        top = model["top8"]
        assert [r["rank"] for r in top] == list(range(1,9))
        assert all(a["score"] >= b["score"] for a,b in zip(top,top[1:]))
        counters["领域"] += 1
        counters["席位"] += 8
        counters["领域内去重样本"] += model["matched"]
        counters["可识别高校记录"] += model["linked"]
        for reason, number in model.get("excluded", {}).items():
            counters[reason] += number
        if model["last_2026"]:
            counters["有2026样本的领域"] += 1
        if model["coverage"][0] and all(n < 8 for n in model["coverage"][0]):
            counters["1950–1979署名较少的领域"] += 1
        stability = min(sum(r["variant_ranks"][i] <= 8 for r in top) for i in range(3))
        index = field["index"]
        overview.append(f"| {index} | {model['name']} | {'、'.join(r['zh'] for r in top[:3])} | "
                        f"{model['eligible']} | {model['matched']} | {stability}/8 | {model['last_2026'] or '—'} |")
        summaries[slug] = {"stability":stability,"candidates":model["eligible"],"coverage":model["coverage"]}
        oa = OUT/"groups"/slug/"0_0_impact.json"
        if oa.exists():
            group = read(oa)
            authors = set()
            for g in group["groups"]:
                iid = g["key"].rsplit("/",1)[-1]
                ror = identity.canonical(identity.mag.get(iid))
                if ror:
                    authors.add(ror)
            overlap = sum(r["ror"] in authors for r in top)
            comparison.append(f"| {index} | {model['name']} | {len(authors)} | {overlap}/8 |")
        details.extend(["",f"## {index} {model['name']}","","分题："+"、".join(model["branches"])+
                        "。各期可识别高校样本篇数按分题排列："+ "、".join("/".join(map(str,x)) for x in model["coverage"])+"。",
                        "", "| 名次 | 高校 | 地区 | 分数 | 样本篇数 | 首末年份 | 情景名次范围 | 论文举例 |",
                        "|---:|---|---|---:|---:|---|---|---|"])
        for row in top:
            years = row["years"]
            scenarios = [row["rank"],*row["variant_ranks"]]
            details.append(f"| {row['rank']} | {row['en']} {row['zh']} | {row['region']} | {row['score']:.2f} | "
                           f"{row['papers']} | {years[0]}–{years[-1]} | {min(scenarios)}–{max(scenarios)} | "
                           + " · ".join(map(proof_link,row["proof"])) + " |")
    assert (counters["领域"],counters["席位"]) == (72,576)
    repeats = []
    for a,b in combinations(ranks.values(),2):
        overlap = sorted({r["ror"] for r in a["top8"]} & {r["ror"] for r in b["top8"]})
        if len(overlap) >= 6:
            repeats.append([a["slug"], b["slug"], len(overlap)])
    save(OUT/"验收.json",{"totals":dict(counters),"fields":summaries,"large_overlap":repeats})
    (OUT/"1950–2026高校榜_逐席依据.md").write_text("\n".join(
        ["# 1950–2026 高校榜逐席依据","","每席列出该校最早、引文最多及最晚的已识别论文。同一篇同时符合多项时只列一次。"]+details
    )+"\n",encoding="utf8")
    heading = [
        "# TECH 1950–2026 年高校科研综合实力榜","",
        f"论文发表范围从 1950 年 1 月 1 日至 {CUTOFF}，2026 年为截至当日的部分年度。"
        f"72 个领域共 {counters['席位']} 席，筛选去重后累计 {counters['领域内去重样本']:,} 条领域内论文记录，"
        f"其中 {counters['可识别高校记录']:,} 条至少关联一所可核实高校。跨领域重叠分别计入。","",
        "## 数据和机构边界","",
        "使用 OpenAIRE 按各领域术语和发表时期分别采集相关度靠前和引文靠前的期刊及会议论文。"
        "另以 Crossref 从指定专业刊抽取高引文 DOI，再回查 OpenAIRE 的关联机构。所有样本按 DOI 去重，无 DOI 时用 OpenAIRE 作品 ID。"
        "早期署名缺漏、检索用语的年代变化、数据库覆盖及非公开成果会影响排序。题名抽样和期刊抽样均为目的性抽样，名次取决于所覆盖的公开研究。","",
        "机构以 ROR 身份为准，独立校区分别计算。机构停用且 ROR 给出唯一同地区继任者时追溯归并。"
        "独立科研院所和企业可占合作份额，但只有可核验的高校有名次。历史部分在每篇论文的已识别机构间分摊，"
        "维持与原近五年榜的作者级分数计数口径区别。每所入榜高校须至少有八篇去重样本，覆盖三个发表年份。","",
        "## 主题准入检查","",
        "题名样本要求词组连续且顺序一致。连字符、大小写和常见单复数统一处理。少数经核验的行业异名和固定倒装同样要求顺序连续。"
        "广谱专业刊也须通过本领域题名规则。稀土页同时要求识别到稀土、镧系或相应矿物，并命中提取、选矿、回收等工艺语义。"
        "复核会排除明确的综述和勘误。逐领域计数以 DOI 或作品 ID 去重，查到独立有效来源的同一篇不计作剔除。","",
        f"在本轮采集样本中，{counters['未通过题名筛选']:,} 条题名检索候选未通过规则，"
        f"{counters['专业刊题名不符']:,} 条专业刊候选未通过领域准入，"
        f"{counters['文献类型']:,} 条候选因题名显示文献类型不符被排除。"
        "这些统计包含 API 初筛噪声。各原因独立计数，同一记录可能符合多项。","",
        "## 计算方式","",
        "同一分题和时期内，题名检索的相关度样本、引文样本和专业刊样本采用 35%、45% 和 20%。"
        "仅覆盖到其中部分样本时，按有效项的相对权重计算。引文用于筛选文献池，每篇入选论文按机构分摊，"
        "避免将一本期刊或单篇极高引论文的全部引文作为高校得分。各分项按有效样本篇数作收缩，再以该组最高值归一并取 0.65 次幂。"
        "设有多个分题的复合领域在在同一时期内等权，分题有至少八篇关联高校的论文时参与计分。","",
        "年代原始权重为 1950–1979 年 25%、1980–1999 年 25%、2000–2019 年 30%、2020–2026 年 20%。"
        "各期权重再按实际证据覆盖缩放，每个分题满 50 篇时早期阶段取得完整计分权重。2026 部分年度在最后一段以一年的名义权重计入。"
        "各年代合计占总分 90%，既有 2021–2025 OpenAlex 综合分占 10%。近五年分项取已达原口径门槛且匹配 ROR 的高校。总分用于同领域比较。","",
        "逐席范围取三组预设参数和基准名次的极值。试算分别提高早期权重、提高近年权重，以及移除近五年附加项。"
        "试算名次范围用于观察取权风险。规模、入选文献和主题覆盖均会影响结果。","",
        "[OpenAIRE Graph API](https://graph.openaire.eu/docs/apis/graph-api/) · "
        "[ROR v2.16](https://zenodo.org/records/24378467) · [逐席依据](1950–2026高校榜_逐席依据.md) · [全部达标候选](高校历史榜_全候选.csv)","",
        "| 页 | 领域 | 前三高校 | 达标候选 | 去重样本 | 调权前八最少重合 | 2026 最晚发表日 |",
        "|---:|---|---|---:|---:|---:|---|",
    ]
    scope_lines = ["", "## 各页检索词和专业刊", ""]
    for field in fields:
        slug = field["slug"]
        scope_lines.extend([f"### {field['index']} {ranks[slug]['name']}", ""])
        for i, branch in enumerate(branches[slug]):
            terms = "、".join(dict.fromkeys(j[3] for j in titles[slug] if j[4] == i))
            journals = "、".join(dict.fromkeys(j[3] for j in venues[slug] if j[1] == i))
            scope_lines.extend([f"- **{branch[0]}**　{terms}。专业刊 ISSN 为 {journals}。"])
            aliases = [f"{base} → {'、'.join(wording)}" for (a_slug,base),wording in TITLE_ALIASES.items()
                       if a_slug == slug and base in {j[3].lower() for j in titles[slug] if j[4] == i}]
            if aliases:
                scope_lines.append("- 题名等义表达　" + "；".join(aliases) + "。")
        scope_lines.append("")
    comparison_lines = [
        "", "## OpenAlex 早期主题样本对照", "",
        f"公开额度内取得 {len(comparison)} 个领域首个分题的 1950–1979 年 OpenAlex 主题前 10% 引用机构分组。"
        "下列对照要求可匹配 ROR，比较其可识别高校全部名单与 1950–2026 年上屏前八，"
        "用于发现机构覆盖差异。OpenAlex 分组未进入综合分。", "",
        "| 页 | 领域 | 高被引分组中可匹配高校 | 跨期前八中可找到的高校 |",
        "|---:|---|---:|---:|",
    ] + comparison
    (OUT/"1950–2026高校榜_方法与结果.md").write_text(
        "\n".join(heading + overview + scope_lines + comparison_lines)+"\n",encoding="utf8")
    print(dict(counters), "large overlaps", len(repeats))


if __name__ == "__main__":
    verify()
