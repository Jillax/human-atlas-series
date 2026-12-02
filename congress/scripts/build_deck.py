#!/usr/bin/env python3
"""Write the 1920x1080 deck from the Top 30 board."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
AXES = ["规模", "渗透", "运转", "立法", "凝聚", "否决", "筹款", "舆论"]
QUALITY = {
    "official": "官网名册",
    "secondary": "公开名单",
    "derived": "按公开规则推出",
}
BRIEFS = {
    "equality": "2008 年由公开出柜的议员发起，要把性取向和性别认同写进联邦民权法。",
    "rsc": "1973 年成立，是众议院共和党里人数最多的保守派党团，每年写一套替代预算。",
    "hfc": "2015 年成立的共和党硬保守派小团体，靠集体投票和议长选举跟党领导层要价。",
    "cpc": "1991 年成立的民主党进步派党团，推动全民医保、更高最低工资和更大规模的社会支出。",
    "ndc": "1997 年成立的民主党中间派党团，把经济增长和能过会的议程放在前面。",
    "capac": "1994 年成立，由民主党亚太裔议员组成，公开议题是移民、民权和反仇恨犯罪。",
    "mainstreet": "共和党里的务实派，前身是共和党主街伙伴，有自己的竞选委员会。",
    "cbc": "1971 年成立，由黑人议员组成，警务改革和投票权长期放在它的议程上。",
    "labor": "民主党劳工党团，和劳联-产联一起发工人议程，没有党团自有的 PAC。",
    "chc": "1976 年成立的民主党西裔党团，反复认领的是移民身份和农工法案。",
    "dwc": "2019 年成立，只收民主党女议员，孕期工作保护是它公开认下的法律。",
    "taiwan": "2002 年成立的众议院连线，两党人数接近，推动美国和台湾的官方往来。",
    "arts": "跨党派艺术党团，名册以民主党为主，关心公共文化拨款。",
    "conservation": "2003 年成立的跨党派国际保育党团，野生动物走私法是秘书处点名的法律。",
    "ccwi": "1977 年成立。按公开规则，现任投票女议员都算成员，除非本人退出。",
    "baltic": "众议院跨党派波罗的海连线，关注爱沙尼亚、拉脱维亚、立陶宛和北约东翼。",
    "rgg": "共和党治理小组，前身是周二小组，走温和共和党路线，有自己的 PAC。",
    "bluedog": "1995 年成立的民主党财政保守派小团体，最常被引用的成绩是法定量入为出。",
    "freethought": "2018 年成立的民主党党团，推动政教分离和无神论者的平等待遇。",
    "hconf": "2003 年成立的共和党西裔会议，和民主党的国会西裔党团不是同一个组织。",
    "japan": "跨党派美日议员连线，名册里两党都有，议题是同盟和贸易。",
    "climate": "众议院气候党团按章程要两党一起加入，现有名册上两党人数接近。",
    "psc": "2017 年成立，章程要求两党大致对等。背书清单很长，真正成法的比例不高。",
    "jewish": "民主党犹太裔党团，人数少，投票高度一致。",
    "nextgen": "跨党派急救党团，两位主席联名催众议院表决下一代 911 的职业分类法案。",
    "steel": "跨党派钢铁党团，两党人数接近，议题是国内钢厂和贸易救济。",
    "constitution": "共和党宪法党团。公开名单偏旧，很多名字已经不在本届。",
    "liberty": "共和党自由意志派小团体，强调削减开支和个人自由，名册不完整。",
    "gaming": "跨党派博彩党团，名册里民主党稍多，关注博彩业的监管和税收。",
    "ohio": "俄亥俄河流域的地区党团。公开名单偏旧，对上现任的人里共和党居多。",
    "staiwan": "2003 年成立的参议院台湾连线，和众议院那条连线分开运作。",
    "blockchain": "2016 年前后成立的跨党派区块链党团，两党都有成员，点名的成法很少。",
}


def party_fields(members: list[dict]) -> tuple[str, str, str]:
    dem = sum(1 for member in members if member.get("bioguide") and member.get("party") == "Democrat")
    rep = sum(1 for member in members if member.get("bioguide") and member.get("party") == "Republican")
    minority = min(dem, rep)
    total = dem + rep
    if total and (minority >= 8 or (minority >= 3 and minority / total >= 0.2)):
        label, code = "跨党派", "x"
    elif dem > rep:
        label, code = "民主党", "d"
    elif rep > dem:
        label, code = "共和党", "r"
    else:
        label, code = "跨党派", "x"
    return label, code, f"民主党 {dem} · 共和党 {rep}"


def blurb(scores: list[float | None]) -> str:
    named = [(AXES[index], score) for index, score in enumerate(scores) if score is not None]
    named.sort(key=lambda item: -item[1])
    highs = [name for name, score in named if score >= 4][:3]
    lows = [name for name, score in named if score <= 1.5][:2]
    parts = []
    if highs:
        parts.append("高在" + "、".join(highs))
    if lows:
        parts.append("低在" + "、".join(lows))
    missing = [AXES[index] for index, score in enumerate(scores) if score is None]
    if missing:
        parts.append("、".join(missing) + "未计")
    return "。".join(parts) + "。"


def main() -> None:
    board = json.loads((ROOT / "data" / "board.json").read_text(encoding="utf-8"))
    rosters = {
        row["caucus_id"]: row
        for row in json.loads((ROOT / "data" / "rosters.json").read_text(encoding="utf-8"))["rosters"]
    }
    top = board["top30"]
    # Count up from 30th to 1st so the film ends on the leader.
    order = [row["caucus_id"] for row in reversed(top)]
    caucuses = {}
    for row in top:
        scores = [row["scores"][str(index)] for index in range(1, 9)]
        label, code, mix = party_fields(rosters[row["caucus_id"]]["members"])
        caucuses[row["caucus_id"]] = {
            "zh": row["zh"],
            "en": row["en"],
            "kicker": f"第 {row['rank']} 名",
            "count": f"名册 {row['matched']} 人 · {QUALITY.get(row['quality'], row['quality'])}",
            "line": blurb(scores),
            "brief": BRIEFS.get(row["caucus_id"], row["en"]),
            "party": label,
            "party_code": code,
            "party_mix": mix,
            "tag": f"已计 {row['non_null_axes']} 轴",
            "composite": row["composite"],
            "scores": scores,
            "rank": row["rank"],
        }
    dropped = "、".join(row["zh"] for row in board["dropped"]) or "无"
    payload = {
        "order": order,
        "caucuses": caucuses,
        "compare": {
            "a": "rsc",
            "b": "hfc",
            "line": "研究委员会向右上鼓：人数、核心席位，债务上限案过了众议院但没有成法。自由党团向左尖：投票一致、议长选举和维基声量。自由党团没有党团点名的法案号。",
        },
        "meta": {
            "kicker": "第 119 届 · 可核名册 · Top 30",
            "deck": f"32 个党团有公开名册并完成打分。这里是综合指数前 30。未进榜：{dropped}。",
            "outro_kicker": "口径边界",
            "outro_title": "前 30，不是全部党团。",
            "outro": [
                "只给查到成员姓名、并能对上现任议员的党团打分。兴趣小组如果没有名册，不进这张榜。",
                "立法轴只记党团自己点名、并能对上法案号的文本。没有这份清单的党团，这一轴仍空着。",
                "否决台账有自由党团两次议长选举，和进步党团 2021 年拖延基础设施表决。其余查过、没有集体否决的记 1 分。",
                "筹款只核党团自有 PAC，窗口是 2025 到 2026 年 10 月。查过没有自有委员会的记 1 分。维基浏览用 2015 到 2026 的月度合计。",
            ],
        },
    }
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>国会党团八维 Top 30</title>
  <link rel="stylesheet" href="deck.css">
</head>
<body>
  <div id="stage"></div>
  <script id="deck-data" type="application/json">{json.dumps(payload, ensure_ascii=False)}</script>
  <script src="deck.js"></script>
</body>
</html>
"""
    (WEB / "deck.html").write_text(html, encoding="utf-8")
    print("scenes", 4 + len(order), "cards", len(order))


if __name__ == "__main__":
    main()
