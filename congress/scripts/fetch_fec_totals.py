#!/usr/bin/env python3
"""Pull multi-cycle FEC totals for caucus-named committees."""

from __future__ import annotations

import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IDS = {
    "C00662221": ("hfc", "controlled", "HOUSE FREEDOM ACTION"),
    "C00587097": ("hfc", "controlled", "HOUSE FREEDOM ACTION FUND"),
    "C00552851": ("hfc", "review", "FREEDOM CAUCUS FUND"),
    "C00147512": ("cbc", "controlled", "CONGRESSIONAL BLACK CAUCUS PAC"),
    "C00409730": ("ndc", "controlled", "NEW DEMOCRAT COALITION ACTION FUND"),
    "C00707125": ("ndc", "controlled", "NEW DEMOCRAT COALITION MAJORITY FUND"),
    "C00550970": ("equality", "review", "EQUALITY PAC"),
}
CYCLES = {2016, 2018, 2020, 2022, 2024, 2026}


def get(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "congress-caucus-radar/0.1"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    rows = []
    for committee_id, (caucus_id, role, name) in IDS.items():
        time.sleep(2)
        url = f"https://api.open.fec.gov/v1/committee/{committee_id}/totals/?api_key=DEMO_KEY&per_page=40"
        try:
            payload = get(url)
        except Exception as exc:  # noqa: BLE001
            print("FAIL", committee_id, exc)
            continue
        cycles = []
        for item in payload.get("results", []):
            cycle = item.get("cycle")
            if cycle not in CYCLES:
                continue
            cycles.append({
                "cycle": cycle,
                "receipts": item.get("receipts"),
                "disbursements": item.get("disbursements"),
            })
        receipts = sum(item["receipts"] or 0 for item in cycles)
        rows.append({
            "committee_id": committee_id,
            "name": name,
            "caucus_id": caucus_id,
            "role": role,
            "cycles": cycles,
            "receipts_2016_2026": receipts,
        })
        print(caucus_id, name, round(receipts))
    out = ROOT / "data" / "raw" / "fec" / "totals.json"
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
