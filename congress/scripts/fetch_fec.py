#!/usr/bin/env python3
"""Search FEC committees with the public DEMO_KEY and save the raw hits."""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "fec"
QUERIES = [
    "HOUSE FREEDOM FUND",
    "RSC PAC",
    "CONGRESSIONAL EQUALITY CAUCUS",
]


def get(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "congress-caucus-radar/0.1"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    found = []
    for query in QUERIES:
        params = urllib.parse.urlencode({
            "q": query,
            "api_key": "DEMO_KEY",
            "per_page": 20,
            "sort": "-receipts",
        })
        url = "https://api.open.fec.gov/v1/committees/?" + params
        try:
            payload = get(url)
        except Exception as exc:  # noqa: BLE001
            print("FAIL", query, exc)
            continue
        rows = []
        for item in payload.get("results", []):
            rows.append({
                "committee_id": item.get("committee_id"),
                "name": item.get("name"),
                "designation": item.get("designation"),
                "committee_type": item.get("committee_type"),
                "cycles": item.get("cycles"),
            })
        print(query, len(rows))
        for row in rows[:8]:
            print(" ", row["committee_id"], row["name"])
        found.append({"query": query, "results": rows})
    (OUT / "committee_search_extra.json").write_text(json.dumps(found, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
