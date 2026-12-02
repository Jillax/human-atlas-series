"""Write the university release methodology and the 72-field result table."""
import csv
import json
import gzip
import re
from collections import Counter

from frontier_release_data import RANK_FILE
from rank_frontier_release import FRAME_DIRS, FRAME_NAMES, OUT, original_by_title


def topic_balance(results):
    """Count explicit English title markers in three composite fields. This is a coverage diagnostic."""
    scopes = {
        "polar-water": [("极地地域", r"\b(?:antarctic\w*|arctic|greenland|polar regions?|polar science)\b"),
                       ("水资源管理", r"\b(?:waters? resources?|water management|water allocation|water scarcity|water supply)\b")],
        "livestock-aquaculture": [("畜牧育种", r"\b(?:livestock|cattle|bovine|porcine|poultry|swine|pig breeding|animal breeding|dairy cow\w*)\b"),
                                  ("水产养殖", r"\b(?:aquacultur\w*|maricultur\w*|aquafeed\w*|fish farm\w*|shrimp farm\w*|farmed fish)\b")],
        "packaging-power-semi": [("芯片封装", r"\b(?:packaging|chiplets?|hybrid bonding|through.silicon vias?|flip.chip|wafer.level package\w*)\b"),
                                ("功率半导体", r"\b(?:power semiconductors?|power devices?|power mosfets?|igbts?|hemt\w*|schottky (?:barrier )?diodes?)\b")]
    }
    out = ["", "## 三个复合领域的检索覆盖", "",
           "以下为各检索组主快照中论文题名明确含有指定英文词的实读篇数。此处不作抽样外推。"
           "两组词都未命中的论文可能使用其他术语或语言，因此本表只说明检索构成，不能用作子领域真实占比。", ""]
    for slug, ((left, left_pattern), (right, right_pattern)) in scopes.items():
        out.extend([f"### {results[slug]['name']}", "",
                    f"| 检索组 | 仅{left}词 | 仅{right}词 | 两组均有 | 均未命中 |",
                    "|---|---:|---:|---:|---:|"])
        for frame, folder in FRAME_DIRS.items():
            counts = Counter()
            with gzip.open(folder / "snapshots" / (slug + ".jsonl.gz"), "rt", encoding="utf-8") as source:
                for line in source:
                    work = json.loads(line)
                    if original_by_title(work):
                        title = work.get("title") or ""
                        counts[bool(re.search(left_pattern, title, re.I)), bool(re.search(right_pattern, title, re.I))] += 1
            out.append(f"| {FRAME_NAMES[frame]} | {counts[True,False]} | {counts[False,True]} | "
                       f"{counts[True,True]} | {counts[False,False]} |")
        out.extend(["", f"匹配表达式：`{left_pattern}` 和 `{right_pattern}`。", ""])
    return out


def main():
    results = json.loads(RANK_FILE.read_bytes())
    audit = json.loads((OUT / "高校定榜_验收.json").read_bytes())
    samples = Counter()
    for field in results.values():
        for source, data in field["sources"].items():
            samples[source] += data["observed"]
    caption = """# TECH 72 领域高校科研综合实力榜

统计范围为 2021–2025 年 OpenAlex 原创期刊与会议论文。逐篇筛去题名明确为综述、勘误、撤稿通知的记录。题名带有 JST 机器翻译标记且无 DOI 的记录也被剔除，以免无法识别原作的译题影响归属或篇数。72 个领域各有八席。分数只用于同一领域内排序。

## 论文与归属

逐篇将论文的总权重 1 均分给全部作者，再在同一作者的机构间均分。未解析署名保留自身份额。高校按 OpenAlex ID 和 ROR 辨识。不同法人校区独立计分。大学联合体和共同运营的研究中心保留其机构份额。确认属单一大学的 Cornell Tech、卢森堡大学 SnT、马里兰大学量子材料中心归回母校。中美两所 Northeastern University 按机构 ID 区分。

每页使用三套互补检索。按领域题名或专题取样，按主要学术主题取样，并对主题与指定会刊交集取样或枚举。年度分层组按入样概率的倒数加权。不限会刊的主题组使用可复现的等概率抽样。各分项在各检索组内归一后加权。同一论文跨检索组只计入一次实际署名证据。

## 综合分

- **产出与高影响。** 在同年同领域内计算高被引前 10% 分数发文，临界同引文量分摊。高被引贡献占本项 80%，分数发文占 20%。
- **引用质量。** 采用高校的同年领域高被引比例。各校的高被引比例向同组高校的产出加权平均值收缩。校方比例的权重为实际观测分数发文量，同组均值的权重为 5。低于均值的高校也保留各自的差异。
- **近期前沿。** 采用 2023–2025 年指定期刊或会议的分数发文。两套检索按 35% 专题组、65% 主题会刊组汇合。仅一组覆盖时使用该组。两组均无覆盖时采用同期分数发文，并逐页注明。
- **工程合作。** 工程与制造类采用有企业共同署名的高被引论文。高被引部分全域缺数据时采用校企合著。专利和转化实绩仍缺独立数据。

除近期会刊外，各分项按 65% 专题组、35% 不限会刊主题组加权。数学的专题组只覆盖少数题名方向，采用 35% 专题组、65% 数学主题组。各分项以同组最大值归一，再取 0.6 次幂。对抽样得到的数量项，以对该项确有贡献的署名论文数 n 作 n/(n+3) 收缩。仅一篇校企高被引合著时，该项保留估计值的四分之一。枚举组计数保留原值。达到证据门槛后，总分直接取各分项加权和。

基础类按产出与高影响、近期、质量采用 50%、30%、20%。信息类采用 35%、40%、25%。工程类采用 40%、20%、15%，另加 25% 工程合作。全领域都无法测量的项按原相对权重分摊。入榜同时要求五年发文量已证下限至少 20 篇，逐篇快照能核对至少 8 篇独立署名且覆盖至少 3 个年份。下限取逐篇去重数和同校同主题 OpenAlex 机构全计数中较大者。分组仅参与资格核查，分数仍来自逐篇样本。分组检索与正式不限会刊主题完全一致时才采用，也可用其高被引子集作保守下限。分组由数据库限定文献类型，题名二次排除综述仅覆盖实际读到的记录。各组存在重合，故其篇数不能相加。未进入分组返回名单的高校仍可通过实际署名数达标。

## 逐页结果

固定同一候选池，逐项增减权重 5 个百分点并等比调整其他权重；依次剔除 2021–2025 中的一个年份，重算剩余年份的全部分项；再分别只用题名专题组或只用不限会刊主题组计算产出、质量和工程合作，指定会刊仍按原定义。下表列出各类情景与基准前八最少重合几席。逐席表中的名次范围是这些情景下的实际最优和最末名次，不具备概率置信区间的含义。达到门槛的高校越接近八所，名单重合越容易，应同时查看候选数和席位名次范围。抽样、指定会刊范围及未公开的工程成果均会影响名次。国家地图使用自身的历史统计范围。

[莱顿排名分数计数与稳定性说明](https://open.leidenranking.com/information/indicators) · [OpenAlex 主题口径](https://help.openalex.org/data/topics/) · [OpenAlex 引用口径](https://help.openalex.org/data/works/citations/) · [逐席署名核验](高校定榜_逐席核验.md) · [逐校分项与估计名次](高校定榜_逐校与分项.csv)
"""
    checks = (f"\n题名与专题组读取 {samples['keyword']:,} 条，主题会刊组读取 {samples['venues']:,} 条，"
              f"不限会刊主题组读取 {samples['topic']:,} 条。发布榜共 {audit['seats']} 席，"
              f"单校最少署名数为 {audit['minimum_top8_records']} 篇。改变分项权重后，最少保留 "
              f"{audit['minimum_weight_sensitivity']}/8 席。\n\n")
    seats = [row for field in results.values() for row in field["top8"]]
    via_group = sum(row["records"] < 20 for row in seats)
    group_fields = sum("eligibility_counts" in f["count_sources"] for f in results.values())
    checks += (f"其中 {len(seats)-via_group} 席在逐篇快照中即可核对至少 20 篇，{via_group} 席由主题机构分组补证五年规模。"
               f"另行取得 {group_fields} 个领域的主题全量机构分组，其余使用已有快照及范围一致的高被引分组。"
               "分组的返回条数、机构身份解析和检索覆盖会影响能获证的候选范围。\n\n")
    excluded = Counter()
    for f in results.values():
        excluded.update(f["excluded_by_title"])
    checks += (f"题名复筛剔除综述 {excluded['review']:,} 条、勘误或撤稿等通知 {excluded['notice']:,} 条、"
               f"无 DOI 且明确标识机器翻译的记录 {excluded['translation_unresolved']:,} 条。"
               "计数在每一领域内按作品 ID 去重，跨领域分别计入。\n\n")
    missing = audit["venue_fallback"]
    checks += f"近期指标用同期分数发文的领域为{'、'.join(results[slug]['name'] for slug in missing) or '无'}。\n\n"
    if audit["no_transfer"]:
        missing = "、".join(results[slug]["name"] for slug in audit["no_transfer"])
        checks += f"工程合作数据缺失的领域为{missing}。\n\n"
    checks += "### 最需要谨慎解读的页面\n\n"
    for f in results.values():
        scope = min(f["frame_sensitivity"].values())
        if scope <= 2 or f["eligible_count"] <= 9:
            checks += (f"- {f['name']}：{f['eligible_count']} 所高校达到证据门槛，改变主体检索后前八最少重合 {scope}/8。"
                       f"基准第八名的情景名次为 {f['top8'][-1]['scenario_rank_range'][0]} 至 "
                       f"{f['top8'][-1]['scenario_rank_range'][1]}。\n")
    checks += "\n"
    mono = {results[slug]["name"]: results[slug] for slug in audit["single_region"]
            if results[slug]["top8"][0]["country"] == "CN"}
    external = {}
    best_unverified = {}
    thresholds = {}
    for f in results.values():
        thresholds[f["name"]] = {15: [], 25: [], "observed": []}
    with (OUT / "高校定榜_逐校与分项.csv").open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            name = row["领域"]
            if name in mono and row["国家或地区"] != "中":
                store = external if row["核验名次"] else best_unverified
                if name not in store:
                    store[name] = row
            n = int(row["实际署名论文数"])
            if n >= 8 and len(row["实际署名年份"].split()) >= 3:
                for gate, pool in thresholds[name].items():
                    ok = n >= 20 if gate == "observed" else int(row["五年发文量已证下限"]) >= gate
                    if ok:
                        pool.append((int(row["全样本估计名次"]), row["OpenAlex ID"]))
    if mono:
        checks += "### 前八均为中国大陆高校的领域\n\n"
        checks += "同时列出达标和证据尚不足的其他地区高校，便于识别样本门槛对国别分布的影响。\n\n"
        checks += "| 领域 | 第八名分数 | 达标的其他地区最高高校 | 名次 | 分数 | 证据不足的其他地区最高分高校 | 逐篇署名 |\n"
        checks += "|---|---:|---|---:|---:|---|---:|\n"
        for name, field in mono.items():
            row = external.get(name, {})
            pending = best_unverified.get(name, {})
            label = row.get("中文名") or row.get("英文名") or "目前无达标高校"
            other = pending.get("中文名") or pending.get("英文名") or "—"
            val = f'{float(row["综合分"]):.2f}' if row else "—"
            checks += (f"| {name} | {field['top8'][-1]['score']:.2f} | {label} | {row.get('核验名次','—')} | "
                       f"{val} | {other} | {pending.get('实际署名论文数','—')} |\n")
        checks += "\n"
    observed_complete = sum(len(pools["observed"]) >= 8 for pools in thresholds.values())
    checks += (f"如果坚持由逐篇署名独立支持 20 篇，{observed_complete}/72 个领域能列满八所。"
               "末三列分别改用 15 篇、25 篇和仅限逐篇核对 20 篇，均保留三年跨度。"
               "单元格为与基准重合席数 / 该门槛可列席数。\n\n")
    table = ["| 页 | 领域 | 前三高校 | 前八地区数 | 达门槛高校 | 前八单校最少署名 | 调权重合 | 剔除一年重合 | 更换检索重合 | 15 篇门槛 | 25 篇门槛 | 逐篇 20 篇 |",
             "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for field in results.values():
        top3 = "、".join(row["zh"] for row in field["top8"][:3])
        countries = len({row["country"] for row in field["top8"]})
        baseline = {row["id"] for row in field["top8"]}
        cutoff_results = []
        for pool in thresholds[field["name"]].values():
            selected = {iid for _, iid in sorted(pool)[:8]}
            cutoff_results.append(f"{len(baseline & selected)}/{len(selected)}")
        table.append(f"| {field['index']} | {field['name']} | {top3} | {countries} | "
                     f"{field['eligible_count']} | {field['minimum_top8_records']} | {min(field['sensitivity'].values())}/8 | "
                     f"{min(field['year_sensitivity'].values())}/8 | {min(field['frame_sensitivity'].values())}/8 | "
                     + ' | '.join(cutoff_results) + ' |')
    config = json.loads((OUT/"collection_config.json").read_bytes())
    topics = json.loads((OUT/"topic_broad"/"collection_config.json").read_bytes())
    scopes = ["", "## 各页实际检索范围", "",
              "题名检索、主题聚类和指定会刊各自覆盖领域的一部分。各行的 OpenAlex 主题、检索词及会刊取自本次使用的冻结配置。", ""]
    for slug, field in results.items():
        topic = topics[slug]
        labels = topic.get("topic_labels", [])
        topic_scope = "、".join(labels) or f"{topic.get('topic_level')}/{topic.get('topic_value')}"
        spec = config[slug]
        assert all(field["sources"][frame]["filter"] for frame in ("keyword", "topic", "venues"))
        source = "题名及摘要" if spec.get("search_attribute", "title_and_abstract.search") == "title_and_abstract.search" else "题名"
        scopes.extend([f"### {field['index']} {field['name']}", "",
                       f"- {source}检索词：{spec['query']}",
                       f"- 不限会刊主题：{topic_scope}",
                       f"- 近期指标：{field['venue_method']}。指定会刊为 " + "、".join(spec["venues"].values()) + "。",
                       ""])
    (OUT / "高校定榜_方法与结果.md").write_text(caption + checks + "\n".join(table + topic_balance(results) + scopes) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()

