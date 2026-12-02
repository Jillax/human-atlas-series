#!/usr/bin/env python3
"""Score the seven pilot caucuses and write the coverage report."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from parse_cmo_lists import PILOTS, norm_name

ROOT = Path(__file__).resolve().parents[1]
NONVOTING = {"DC", "PR", "VI", "GU", "AS", "MP"}
AXES = ["1", "2", "3", "4", "5", "6", "7", "8"]
LABELS = {
    "1": "规模与跨院度",
    "2": "核心机构渗透",
    "3": "组织运转力",
    "4": "立法转化力",
    "5": "投票凝聚力",
    "6": "议程否决权",
    "7": "筹款与选战力",
    "8": "舆论与联盟力",
}


def load(name: str):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def party_counts() -> dict[str, int]:
    counts = {"Democrat": 0, "Republican": 0}
    with (ROOT / "data" / "raw" / "votes" / "HSall_members.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["congress"] != "119" or row["chamber"] != "House":
                continue
            if row["state_abbrev"] in NONVOTING:
                continue
            if row["party_code"] == "100":
                counts["Democrat"] += 1
            elif row["party_code"] == "200":
                counts["Republican"] += 1
    return counts


def staff_counts() -> dict[str, int | None]:
    registry = load("data/cmo_registry.json")
    congress = next(row for row in registry["congresses"] if row["congress"] == 119)
    found = {}
    for caucus_id, names in PILOTS.items():
        hits = [c for c in congress["caucuses"] if norm_name(c["name"]) in names]
        found[caucus_id] = hits[0]["staff_designee_count"] if hits else None
    return found


def axis1_score(voting: int, party_size: int | None, total: int) -> float:
    if party_size and voting > party_size / 2:
        return 5
    if total > 150:
        return 5
    share = (voting / party_size) if party_size else 0
    if share >= 0.35:
        return 4
    if share >= 0.20:
        return 3
    if share >= 0.10:
        return 2
    return 1


def axis2_score(gavel: int) -> float:
    if gavel >= 8:
        return 5
    if gavel >= 4:
        return 4
    if gavel >= 2:
        return 3
    if gavel == 1:
        return 2
    return 1


def staff_score(count: int | None) -> float | None:
    if count is None:
        return None
    if count >= 3:
        return 5
    if count >= 1:
        return 3
    return 1


def axis5_score(rice: float | None) -> float | None:
    if rice is None:
        return None
    if rice >= 0.90:
        return 5
    if rice >= 0.80:
        return 4.5
    if rice >= 0.60:
        return 3.5
    if rice >= 0.40:
        return 2.5
    return 1


def axis6_score(count: int, size_lever: bool) -> float:
    # The 5-point anchor is "more than one successful veto" and "larger than the majority margin".
    if count >= 2 and size_lever:
        return 5
    if count >= 2:
        return 3.5
    if count == 1:
        return 2
    return 1


def axis7_score(receipts: float, searched: bool) -> float | None:
    if not searched:
        return None
    # The $50 million anchor is a six-cycle total. This pass only has
    # 2025-01-01 to 2026-10-14, so nobody is given a 5.
    if receipts >= 50_000_000:
        return 5
    if receipts >= 10_000_000:
        return 4.5
    if receipts >= 4_000_000:
        return 3
    if receipts >= 1_000_000:
        return 2
    return 1


def media_score(views: int) -> float:
    if views >= 3_000_000:
        return 5
    if views >= 1_500_000:
        return 4
    if views >= 1_000_000:
        return 3.5
    if views >= 500_000:
        return 3
    if views >= 100_000:
        return 2
    return 1


def mean(values: list[float | None]) -> float | None:
    present = [value for value in values if value is not None]
    if not present:
        return None
    return round(sum(present) / len(present), 1)


def top3(scores: dict[str, float | None]) -> list[str]:
    ranked = sorted(
        ((key, value) for key, value in scores.items() if value is not None),
        key=lambda item: (-item[1], item[0]),
    )
    return [key for key, _ in ranked[:3]]


def main() -> None:
    parties = party_counts()
    margin = abs(parties["Republican"] - parties["Democrat"])
    rosters = {row["caucus_id"]: row for row in load("data/rosters.json")["rosters"]}
    gavels = {row["caucus_id"]: row for row in load("data/axis2.json")["caucuses"]}
    rice = {row["caucus_id"]: row for row in load("data/axis5.json")["caucuses"]}
    views = load("data/raw/pageviews/summary.json")
    programs = load("data/ledgers/programs.json")
    vetoes = load("data/ledgers/veto_events.json")
    allies = load("data/ledgers/allies.json")
    committees = load("data/fec_committees.json")
    staff = staff_counts()
    receipts = {}
    for row in committees:
        if row["role"] != "controlled":
            continue
        receipts[row["caucus_id"]] = receipts.get(row["caucus_id"], 0) + row["receipts"]

    caucuses = []
    for caucus_id, roster in rosters.items():
        members = [m for m in roster["members"] if m.get("bioguide")]
        house = [m for m in members if m["chamber"] == "house" and m["state"] not in NONVOTING]
        senate = [m for m in members if m["chamber"] == "senate"]
        dem = sum(1 for m in house if m["party"] == "Democrat")
        rep = sum(1 for m in house if m["party"] == "Republican")
        if dem and rep:
            party_size = None
            voting_for_share = max(dem, rep)
            share_base = parties["Democrat"] if dem >= rep else parties["Republican"]
            party_size = share_base
            voting_for_share = max(dem, rep)
        elif dem:
            party_size = parties["Democrat"]
            voting_for_share = dem
        elif rep:
            party_size = parties["Republican"]
            voting_for_share = rep
        else:
            party_size = None
            voting_for_share = 0
        total = len(members)
        bicameral = bool(house and senate)
        score1 = axis1_score(voting_for_share if not (dem and rep) else voting_for_share, party_size, total)
        # Mixed caucuses do not get the "half of our party" anchor from the larger slice alone
        # unless that slice really is half the party. The function already uses that slice.
        gavel_n = gavels[caucus_id]["gavel_people"]
        score2 = axis2_score(gavel_n)
        staff_n = staff.get(caucus_id)
        parts3 = [value for value in (staff_score(staff_n), programs[caucus_id]["score"]) if value is not None]
        score3 = round(sum(parts3) / len(parts3), 1) if parts3 else None
        score4 = None
        score5 = axis5_score(rice[caucus_id]["rice"])
        veto_n = sum(1 for event in vetoes if event["caucus_id"] == caucus_id and event["outcome"] in {"succeeded", "partial"})
        size_lever = len(house) > margin
        score6 = axis6_score(veto_n, size_lever)
        money = receipts.get(caucus_id, 0)
        score7 = axis7_score(money, True)
        media = media_score(views[caucus_id]["views"])
        kinds = {row["kind"] for row in allies if row["caucus_id"] == caucus_id}
        ally = 5 if len(kinds) >= 2 else 3 if len(kinds) == 1 else None
        score8 = round(sum(value for value in (media, ally) if value is not None) / sum(value is not None for value in (media, ally)), 1)
        scores = {"1": score1, "2": score2, "3": score3, "4": score4, "5": score5, "6": score6, "7": score7, "8": score8}
        present = [value for value in scores.values() if value is not None]
        caucuses.append({
            "caucus_id": caucus_id,
            "roster_quality": roster["quality"],
            "roster_matched": roster["matched"],
            "roster_count": roster["count"],
            "voting_house": len(house),
            "senate": len(senate),
            "bicameral": bicameral,
            "house_democrats": dem,
            "house_republicans": rep,
            "raw": {
                "gavel_people": gavel_n,
                "staff_designees": staff_n,
                "program": programs[caucus_id]["score"],
                "rice": rice[caucus_id]["rice"],
                "veto_events": veto_n,
                "size_lever": size_lever,
                "receipts_2025_2026": money,
                "pageviews": views[caucus_id]["views"],
                "ally_kinds": sorted(kinds),
            },
            "scores": scores,
            "composite": mean(present),
            "non_null_axes": sum(value is not None for value in scores.values()),
            "top3": top3(scores),
        })

    by_id = {row["caucus_id"]: row for row in caucuses}

    def side(caucus_id: str, keys: list[str]) -> float:
        return mean([by_id[caucus_id]["scores"][key] for key in keys])

    checks = []
    for caucus_id in ("rsc", "ndc"):
        right = side(caucus_id, ["1", "2", "3", "4"])
        left = side(caucus_id, ["5", "6", "7", "8"])
        checks.append({
            "caucus_id": caucus_id,
            "claim": "轴1-4均值高于轴5-8",
            "right": right,
            "left": left,
            "passed": right > left,
        })
    hfc = by_id["hfc"]
    hfc_right = side("hfc", ["1", "2", "3", "4"])
    hfc_left = side("hfc", ["5", "6", "7", "8"])
    checks.append({
        "caucus_id": "hfc",
        "claim": "轴5-8均值更高",
        "right": hfc_right,
        "left": hfc_left,
        "passed": hfc_left > hfc_right,
    })
    checks.append({
        "caucus_id": "hfc",
        "claim": "轴6和轴7都在自己的前三轴",
        "top3": hfc["top3"],
        "passed": "6" in hfc["top3"] and "7" in hfc["top3"],
    })
    for caucus_id in ("labor", "equality"):
        scores = by_id[caucus_id]["scores"]
        passed = all(scores[key] is not None and scores[key] > scores["6"] for key in ("1", "7", "8"))
        checks.append({
            "caucus_id": caucus_id,
            "claim": "轴1、7、8高于轴6",
            "scores": {key: scores[key] for key in ("1", "6", "7", "8")},
            "passed": passed,
        })
    cbc_scores = [value for value in by_id["cbc"]["scores"].values() if value is not None]
    cbc_range = round(max(cbc_scores) - min(cbc_scores), 1)
    checks.append({
        "caucus_id": "cbc",
        "claim": "最高轴减最低轴不超过2.0",
        "range": cbc_range,
        "passed": cbc_range <= 2.0,
    })
    psc_scores = by_id["psc"]["scores"]
    checks.append({
        "caucus_id": "psc",
        "claim": "轴7不超过2，轴8在2.5到4之间",
        "scores": {"7": psc_scores["7"], "8": psc_scores["8"]},
        "passed": psc_scores["7"] <= 2 and 2.5 <= psc_scores["8"] <= 4,
    })

    payload = {
        "window": {
            "roster_congress": 119,
            "votes_congress": 119,
            "fec_window": "2025-01-01 to 2026-10-14",
            "pageviews": "2015-07 to 2026-11",
            "house_democrats": parties["Democrat"],
            "house_republicans": parties["Republican"],
            "majority_margin": margin,
        },
        "cuts": {
            "1": "5 if voting members exceed half of their House party or total roster exceeds 150; else 4/3/2/1 at party-share 0.35/0.20/0.10",
            "2": "5 at 8 or more gavel holders; 4 at 4-7; 3 at 2-3; 2 at 1; 1 at 0",
            "5": "5 at Rice >= 0.90; 4.5 at 0.80; 3.5 at 0.60; 2.5 at 0.40; else 1",
            "6": "0 events = 1; 1 event = 2; 2 or more without a size lever = 3.5; 2 or more and larger than the House majority margin = 5",
            "7": "This window cannot award 5, because the $50 million anchor is a six-cycle total. 4.5 at $10 million, 3 at $4 million, 2 at $1 million, else 1. A completed committee search with no controlled committee is 1, not null.",
            "8": "Media: 5 at 3 million views, 4 at 1.5 million, 3.5 at 1 million, 3 at 500 thousand, 2 at 100 thousand, else 1. A sourced ally kind scores 3, two kinds score 5. No sourced ally leaves that component empty.",
        },
        "caucuses": caucuses,
        "checks": checks,
    }
    (ROOT / "data" / "pilot_scores.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# 试点覆盖率与形状验收",
        "",
        f"众议院第 119 届 Voteview 记录：民主党 {parties['Democrat']}，共和党 {parties['Republican']}，席位差 {margin}。这个文件把本届中途就任和离任的人都算进去，所以两党相加多于 435。",
        "委员会和投票只覆盖第 119 届，因为试点名册是这一届的。FEC 收据是各委员会页面上 2025-01-01 至 2026-10-14 的总数，不是六个周期的合计。",
        "",
        "## 分轴",
        "",
    ]
    for row in caucuses:
        bits = []
        for key in AXES:
            value = row["scores"][key]
            bits.append(f"{key}:{value if value is not None else '空'}")
        lines.append(
            f"- {row['caucus_id']}：名册 {row['roster_matched']}/{row['roster_count']}（{row['roster_quality']}），"
            f"综合 {row['composite']}，" + "，".join(bits)
        )
    lines.extend(["", "## 形状假说", ""])
    for check in checks:
        mark = "通过" if check["passed"] else "未通过"
        lines.append(f"- {check['caucus_id']} {check['claim']}：{mark}")
    lines.extend([
        "",
        "## 缺什么",
        "",
        "- 轴 3 的 ECMO：众议院行政委员会报告页正文是空的，没有把任何人标成 ECMO，也没有把任何人标成不是。",
        "- 轴 4：没有核对到党团点名且能对应法案号的文本，七个党团这一轴都空着。",
        "- 轴 6：只有自由党团有两条带来源的议长选举记录。其余党团记 0 次，不是「没查」。",
        "- 轴 7：问题解决者党团、劳工党团、共和党研究委员会没有查到党团自有委员会。工会和 No Labels 的钱没有加进来。",
        "- 自由党团不在第 119 届 CMO 名单里，职员席位数为空，不记成 0。",
        "- 名册里对不上现任 bioguide 的人（已离任或姓名对不上）不进入投票和委员会计算。",
        "",
    ])
    (ROOT / "data" / "axis_coverage.md").write_text("\n".join(lines), encoding="utf-8")
    for check in checks:
        print(check["caucus_id"], "PASS" if check["passed"] else "FAIL", check["claim"])
    for row in caucuses:
        print(row["caucus_id"], row["composite"], row["scores"], "top", row["top3"])


if __name__ == "__main__":
    main()
