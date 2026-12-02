#!/usr/bin/env python3
"""Axis 5: within-caucus Rice index on contested 119th-Congress roll calls."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "votes"
YEA = {"1"}
NAY = {"6"}


def load_icpsr() -> dict[str, str]:
    """bioguide -> icpsr for members who appear in the 119th Congress."""
    found: dict[str, str] = {}
    with (RAW / "HSall_members.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["congress"] != "119" or not row["bioguide_id"]:
                continue
            found[row["bioguide_id"]] = row["icpsr"]
    return found


def load_votes(path: Path) -> tuple[dict[str, dict[str, str]], dict[str, dict[str, int]]]:
    """roll -> {icpsr: yea/nay}, and roll -> overall yea/nay counts."""
    by_roll: dict[str, dict[str, str]] = defaultdict(dict)
    totals: dict[str, dict[str, int]] = defaultdict(lambda: {"yea": 0, "nay": 0})
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            side = None
            if row["cast_code"] in YEA:
                side = "yea"
            elif row["cast_code"] in NAY:
                side = "nay"
            if side is None:
                continue
            by_roll[row["rollnumber"]][row["icpsr"]] = side
            totals[row["rollnumber"]][side] += 1
    return by_roll, totals


def rice_for(icpsrs: set[str], by_roll, totals) -> dict:
    scores = []
    for roll, votes in by_roll.items():
        total = totals[roll]["yea"] + totals[roll]["nay"]
        if total < 20:
            continue
        winner = max(totals[roll]["yea"], totals[roll]["nay"]) / total
        if winner >= 0.80:
            continue
        yea = nay = 0
        for icpsr in icpsrs:
            side = votes.get(icpsr)
            if side == "yea":
                yea += 1
            elif side == "nay":
                nay += 1
        if yea + nay < 5:
            continue
        scores.append(abs(yea - nay) / (yea + nay))
    if not scores:
        return {"rice": None, "contested_votes": 0}
    return {
        "rice": round(sum(scores) / len(scores), 4),
        "contested_votes": len(scores),
    }


def main() -> None:
    bioguide_icpsr = load_icpsr()
    house_votes, house_totals = load_votes(RAW / "H119_votes.csv")
    senate_votes, senate_totals = load_votes(RAW / "S119_votes.csv")
    rosters = json.loads((ROOT / "data" / "rosters.json").read_text(encoding="utf-8"))["rosters"]
    results = []
    for roster in rosters:
        house_ids = set()
        senate_ids = set()
        missing = 0
        for member in roster["members"]:
            bioguide = member.get("bioguide")
            if not bioguide:
                continue
            icpsr = bioguide_icpsr.get(bioguide)
            if not icpsr:
                missing += 1
                continue
            if member["chamber"] == "senate":
                senate_ids.add(icpsr)
            else:
                house_ids.add(icpsr)
        parts = []
        weights = []
        if house_ids:
            part = rice_for(house_ids, house_votes, house_totals)
            if part["rice"] is not None:
                parts.append(part["rice"])
                weights.append(len(house_ids))
        else:
            part = {"rice": None, "contested_votes": 0}
        senate = {"rice": None, "contested_votes": 0}
        if senate_ids:
            senate = rice_for(senate_ids, senate_votes, senate_totals)
            if senate["rice"] is not None:
                parts.append(senate["rice"])
                weights.append(len(senate_ids))
        rice = None
        if weights:
            rice = round(sum(value * weight for value, weight in zip(parts, weights)) / sum(weights), 4)
        results.append({
            "caucus_id": roster["caucus_id"],
            "congress": 119,
            "house_members_in_voteview": len(house_ids),
            "senate_members_in_voteview": len(senate_ids),
            "matched_without_icpsr": missing,
            "house": part if house_ids else {"rice": None, "contested_votes": 0},
            "senate": senate,
            "rice": rice,
            "binding_rule": False,
            "note": "莱斯指数只在胜方不足 80% 的记名表决上计算，并且只数 Yea/Nay。没有把章程加分算进去。",
        })
        print(roster["caucus_id"], "rice", rice, "house votes", results[-1]["house"]["contested_votes"])
    (ROOT / "data" / "axis5.json").write_text(
        json.dumps({"source": "https://voteview.com/articles/data_help_votes", "caucuses": results}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
