#!/usr/bin/env python3
"""Axis 2: A-class committee gavels and elected leadership for the 119th Congress."""

from __future__ import annotations

import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
A_CLASS = {
    "HSAP": "House Appropriations",
    "HSWM": "House Ways and Means",
    "HSRU": "House Rules",
    "HSIF": "House Energy and Commerce",
    "SSAP": "Senate Appropriations",
    "SSFI": "Senate Finance",
    "SSRA": "Senate Rules and Administration",
}
# Elected floor and conference chairs only. Source: https://www.house.gov/leadership
# retrieved 2026-12-02. Senate top posts are not on that page; see leadership note.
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


def main() -> None:
    import csv
    names = {}
    with (RAW / "legislators" / "legislators-current.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            names[row["bioguide_id"]] = row["full_name"]
    for bioguide, role in LEADERSHIP.items():
        print("leadership", role, names.get(bioguide, "MISSING " + bioguide))

    membership = yaml.safe_load((RAW / "committees" / "committee-membership-current.yaml").read_text(encoding="utf-8"))
    seats: dict[str, list[str]] = {}
    for committee_id, label in A_CLASS.items():
        for person in membership.get(committee_id, []):
            title = (person.get("title") or "").strip().lower()
            if title in GAVEL_TITLES:
                seats.setdefault(person["bioguide"], []).append(f"{label}: {person.get('title')}")
    for bioguide, role in LEADERSHIP.items():
        seats.setdefault(bioguide, []).append(role)

    rosters = json.loads((ROOT / "data" / "rosters.json").read_text(encoding="utf-8"))["rosters"]
    results = []
    for roster in rosters:
        holders = []
        for member in roster["members"]:
            bioguide = member.get("bioguide")
            if bioguide and bioguide in seats:
                holders.append({"bioguide": bioguide, "name": member["name"], "seats": seats[bioguide]})
        results.append({
            "caucus_id": roster["caucus_id"],
            "congress": 119,
            "gavel_people": len(holders),
            "roster_matched": roster["matched"],
            "holders": holders,
            "note": "只有第 119 届名册，所以只对上现任委员会快照，不回推第 114–118 届。",
        })
        print(roster["caucus_id"], len(holders), [h["name"] for h in holders])
    payload = {
        "source_committees": "https://github.com/unitedstates/congress-legislators/blob/main/committee-membership-current.yaml",
        "source_leadership": "https://www.house.gov/leadership",
        "a_class": A_CLASS,
        "caucuses": results,
    }
    (ROOT / "data" / "axis2.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
