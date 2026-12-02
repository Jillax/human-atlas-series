#!/usr/bin/env python3
"""Score every rostered caucus and keep the Top 30."""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

from parse_cmo_lists import norm_name
from score_axis5 import load_icpsr, load_votes, rice_for
from score_pilot import (
    NONVOTING,
    axis1_score,
    axis2_score,
    axis5_score,
    axis6_score,
    axis7_score,
    media_score,
    party_counts,
    staff_score,
)

ROOT = Path(__file__).resolve().parents[1]
A_CLASS = {
    "HSAP": "House Appropriations",
    "HSWM": "House Ways and Means",
    "HSRU": "House Rules",
    "HSIF": "House Energy and Commerce",
    "SSAP": "Senate Appropriations",
    "SSFI": "Senate Finance",
    "SSRA": "Senate Rules and Administration",
}
LEADERSHIP = {
    "J000299": "Speaker",
    "S001176": "House Majority Leader",
    "E000294": "House Majority Whip",
    "J000294": "House Democratic Leader",
    "C001101": "House Democratic Whip",
    "M001136": "House Republican Conference Chair",
    "A000371": "House Democratic Caucus Chair",
}
GAVEL_TITLES = {"chair", "chairman", "chairwoman", "ranking member"}
PILOT_IDS = {"cbc", "ndc", "psc", "equality", "labor", "rsc", "hfc"}
WIKI_TITLES = {
    "cbc": "Congressional_Black_Caucus",
    "ndc": "New_Democrat_Coalition",
    "psc": "Problem_Solvers_Caucus",
    "equality": "Congressional_Equality_Caucus",
    "labor": "Labor_Caucus_(United_States)",
    "rsc": "Republican_Study_Committee",
    "hfc": "Freedom_Caucus",
    "cpc": "Congressional_Progressive_Caucus",
    "mainstreet": "Republican_Main_Street_Partnership",
    "rgg": "Republican_Governance_Group",
    "bluedog": "Blue_Dog_Coalition",
    "dwc": "Democratic_Women's_Caucus",
    "ccwi": "Congressional_Caucus_for_Women's_Issues",
    "hconf": "Congressional_Hispanic_Conference",
    "taiwan": "Congressional_Taiwan_Caucus",
    "climate": "Climate_Solutions_Caucus",
    "chc": "Congressional_Hispanic_Caucus",
    "capac": "Congressional_Asian_Pacific_American_Caucus",
    "steel": "Congressional_Steel_Caucus",
    "liberty": "Liberty_Caucus",
    "nextgen": "Congressional_NextGen_9-1-1_Caucus",
    "freethought": "Congressional_Freethought_Caucus",
    "arts": "Congressional_Arts_Caucus",
    "baltic": "House_Baltic_Caucus",
    "gaming": "Congressional_Gaming_Caucus",
    "blockchain": "Congressional_Blockchain_Caucus",
    "constitution": "Congressional_Constitution_Caucus",
    "japan": "U.S.–Japan_Caucus",
    "ohio": "Ohio_River_Basin_Congressional_Caucus",
    "conservation": "United_States_Congressional_International_Conservation_Caucus",
    "jewish": "Congressional_Jewish_Caucus",
    "staiwan": "Senate_Taiwan_Caucus",
}
STAFF_NAMES = {
    "cbc": "Congressional Black Caucus",
    "ndc": "New Democrat Coalition",
    "psc": "Congressional Problem Solvers Caucus",
    "equality": "Congressional Equality Caucus",
    "labor": "Congressional Labor Caucus",
    "rsc": "Republican Study Committee",
    "cpc": "Congressional Progressive Caucus",
    "mainstreet": "Republican Main Street Caucus",
    "dwc": "Democratic Women's Caucus",
    "hconf": "Congressional Hispanic Conference",
    "taiwan": "Congressional Taiwan Caucus",
    "climate": "Climate Solutions Caucus",
    "chc": "Congressional Hispanic Caucus",
    "capac": "Congressional Asian Pacific American Caucus",
    "steel": "Congressional Steel Caucus",
    "nextgen": "Congressional NextGen 9-1-1 Caucus",
    "freethought": "Congressional Freethought Caucus",
    "arts": "Congressional Arts Caucus",
    "baltic": "Baltic Caucus",
    "gaming": "Congressional Gaming Caucus",
    "japan": "U.S.- Japan Caucus",
    "ohio": "Congressional Ohio River Basin Caucus",
    "conservation": "Congressional International Conservation Caucus",
    "jewish": "Congressional Jewish Caucus",
}
WIKI_TITLES["japan"] = "U.S.\u2013Japan_Caucus"
WIKI_TITLES["conservation"] = "United_States_Congressional_International_Conservation_Caucus"


def nearest_half(value: float) -> float:
    return round(value * 2) / 2


def _recent_points(rate: float) -> float:
    if rate <= 0:
        return 1
    if rate < 0.25:
        return 2
    if rate < 0.5:
        return 3.5
    return 4.5


def _historic_points(landmarks: int) -> float:
    return {0: 1, 1: 2, 2: 3, 3: 4}.get(landmarks, 5)


def axis4_score(bills: list[dict]) -> float | None:
    if not bills:
        return None
    recent = [bill for bill in bills if int(bill.get("congress") or 0) >= 114]
    landmarks = sum(1 for bill in bills if bill.get("landmark"))
    historic = _historic_points(landmarks)
    if not recent:
        return historic
    rate = sum(1 for bill in recent if bill["became_law"]) / len(recent)
    if rate >= 0.5 and landmarks >= 4:
        return 5
    return nearest_half(0.6 * _recent_points(rate) + 0.4 * historic)


def gavels() -> dict[str, list[str]]:
    membership = yaml.safe_load(
        (ROOT / "data" / "raw" / "committees" / "committee-membership-current.yaml").read_text(encoding="utf-8")
    )
    seats: dict[str, list[str]] = {}
    for committee_id in A_CLASS:
        for person in membership.get(committee_id, []):
            title = (person.get("title") or "").strip().lower()
            if title in GAVEL_TITLES:
                seats.setdefault(person["bioguide"], []).append(committee_id)
    for bioguide in LEADERSHIP:
        seats.setdefault(bioguide, []).append("leadership")
    return seats


def staff_index() -> dict[str, int]:
    registry = json.loads((ROOT / "data" / "cmo_registry.json").read_text(encoding="utf-8"))
    congress = next(row for row in registry["congresses"] if row["congress"] == 119)
    by_name = {norm_name(row["name"]): row["staff_designee_count"] for row in congress["caucuses"]}
    found = {}
    for caucus_id, name in STAFF_NAMES.items():
        count = by_name.get(norm_name(name))
        if count is not None:
            found[caucus_id] = count
    return found


def pageviews(title: str) -> int | None:
    url = (
        "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
        f"en.wikipedia/all-access/user/{urllib.parse.quote(title)}/monthly/2015070100/2026110100"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "congress-caucus-radar/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None
    return sum(item["views"] for item in payload.get("items", []))


def main() -> None:
    parties = party_counts()
    margin = abs(parties["Republican"] - parties["Democrat"])
    seats = gavels()
    staff = staff_index()
    programs = json.loads((ROOT / "data" / "ledgers" / "programs.json").read_text(encoding="utf-8"))
    vetoes = json.loads((ROOT / "data" / "ledgers" / "veto_events.json").read_text(encoding="utf-8"))
    bills = json.loads((ROOT / "data" / "ledgers" / "bills.json").read_text(encoding="utf-8"))
    allies = json.loads((ROOT / "data" / "ledgers" / "allies.json").read_text(encoding="utf-8"))
    committees = json.loads((ROOT / "data" / "fec_committees.json").read_text(encoding="utf-8"))
    receipts = {}
    for row in committees:
        if row.get("role") == "controlled":
            receipts[row["caucus_id"]] = receipts.get(row["caucus_id"], 0) + row["receipts"]
    saved_views = json.loads((ROOT / "data" / "raw" / "pageviews" / "summary.json").read_text(encoding="utf-8"))
    icpsr = load_icpsr()
    house_votes, house_totals = load_votes(ROOT / "data" / "raw" / "votes" / "H119_votes.csv")
    senate_votes, senate_totals = load_votes(ROOT / "data" / "raw" / "votes" / "S119_votes.csv")
    rosters = json.loads((ROOT / "data" / "rosters.json").read_text(encoding="utf-8"))["rosters"]

    rows = []
    for roster in rosters:
        caucus_id = roster["caucus_id"]
        members = [m for m in roster["members"] if m.get("bioguide")]
        house = [m for m in members if m["chamber"] == "house" and m["state"] not in NONVOTING]
        senate = [m for m in members if m["chamber"] == "senate"]
        dem = sum(1 for m in house if m["party"] == "Democrat")
        rep = sum(1 for m in house if m["party"] == "Republican")
        if dem >= rep and dem:
            party_size, voting = parties["Democrat"], dem
        elif rep:
            party_size, voting = parties["Republican"], rep
        else:
            party_size, voting = None, 0
        score1 = axis1_score(voting, party_size, len(members))
        holder_ids = {m["bioguide"] for m in members if m["bioguide"] in seats}
        score2 = axis2_score(len(holder_ids))
        staff_n = staff.get(caucus_id)
        program = programs.get(caucus_id, {}).get("score")
        parts3 = [value for value in (staff_score(staff_n), program) if value is not None]
        score3 = round(sum(parts3) / len(parts3), 1) if parts3 else None
        claimed = [bill for bill in bills if bill["caucus_id"] == caucus_id]
        score4 = axis4_score(claimed)
        house_ids, senate_ids = set(), set()
        for member in members:
            code = icpsr.get(member["bioguide"])
            if not code:
                continue
            (senate_ids if member["chamber"] == "senate" else house_ids).add(code)
        parts, weights = [], []
        if house_ids:
            part = rice_for(house_ids, house_votes, house_totals)
            if part["rice"] is not None:
                parts.append(part["rice"])
                weights.append(len(house_ids))
        if senate_ids:
            part = rice_for(senate_ids, senate_votes, senate_totals)
            if part["rice"] is not None:
                parts.append(part["rice"])
                weights.append(len(senate_ids))
        rice = round(sum(v * w for v, w in zip(parts, weights)) / sum(weights), 4) if weights else None
        score5 = axis5_score(rice)
        veto_n = sum(1 for event in vetoes if event["caucus_id"] == caucus_id and event["outcome"] in {"succeeded", "partial"})
        score6 = axis6_score(veto_n, len(house) > margin)
        score7 = axis7_score(receipts.get(caucus_id, 0), True)
        if caucus_id in saved_views and saved_views[caucus_id].get("views") is not None:
            views = saved_views[caucus_id]["views"]
        else:
            title = WIKI_TITLES.get(caucus_id)
            views = pageviews(title) if title else None
            if views is not None:
                saved_views[caucus_id] = {"views": views}
        media = media_score(views) if views is not None else None
        kinds = {row["kind"] for row in allies if row["caucus_id"] == caucus_id}
        ally = 5 if len(kinds) >= 2 else 3 if len(kinds) == 1 else None
        parts8 = [value for value in (media, ally) if value is not None]
        score8 = round(sum(parts8) / len(parts8), 1) if parts8 else None
        scores = {
            "1": score1,
            "2": score2,
            "3": score3,
            "4": score4,
            "5": score5,
            "6": score6,
            "7": score7,
            "8": score8,
        }
        present = [value for value in scores.values() if value is not None]
        if score1 is None or score5 is None or len(present) < 3:
            print("skip", caucus_id)
            continue
        composite = round(sum(present) / len(present), 1)
        rows.append({
            "caucus_id": caucus_id,
            "zh": roster.get("zh") or roster.get("en"),
            "en": roster.get("en"),
            "quality": roster.get("quality"),
            "source_url": roster.get("source_url"),
            "note": roster.get("note"),
            "matched": roster["matched"],
            "count": roster["count"],
            "voting_house": len(house),
            "senate": len(senate),
            "scores": scores,
            "composite": composite,
            "non_null_axes": len(present),
            "raw": {
                "rice": rice,
                "gavel_people": len(holder_ids),
                "pageviews": views,
                "staff": staff_n,
                "claimed_bills": len(claimed),
                "laws": sum(1 for bill in claimed if bill["became_law"]),
                "receipts": receipts.get(caucus_id, 0),
                "veto_events": veto_n,
            },
        })
        print(f"{caucus_id:14} {composite:4} axes {len(present)} n {roster['matched']}")

    rows.sort(key=lambda row: (-row["composite"], -row["scores"]["1"], -row["matched"], row["caucus_id"]))
    top = rows[:30]
    for index, row in enumerate(top, start=1):
        row["rank"] = index
    payload = {
        "scored": len(rows),
        "house_democrats": parties["Democrat"],
        "house_republicans": parties["Republican"],
        "majority_margin": margin,
        "top30": top,
        "dropped": [
            {"caucus_id": row["caucus_id"], "zh": row["zh"], "composite": row["composite"]}
            for row in rows[30:]
        ],
    }
    (ROOT / "data" / "board.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    (ROOT / "data" / "raw" / "pageviews" / "summary.json").write_text(
        json.dumps(saved_views, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("top", len(top), "of", len(rows))
    for row in top:
        print(f"{row['rank']:2} {row['composite']:4} {row['zh']}")


if __name__ == "__main__":
    main()
