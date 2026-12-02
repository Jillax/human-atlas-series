#!/usr/bin/env python3
"""Download legislator crosswalks, committee files, vote files, and roster pages."""

from __future__ import annotations

import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
UA = {"User-Agent": "congress-caucus-radar/0.1 (research; local scoring)"}

FILES = {
    "legislators/legislators-current.csv": "https://unitedstates.github.io/congress-legislators/legislators-current.csv",
    "legislators/legislators-historical.csv": "https://unitedstates.github.io/congress-legislators/legislators-historical.csv",
    "committees/committee-membership-current.yaml": "https://raw.githubusercontent.com/unitedstates/congress-legislators/main/committee-membership-current.yaml",
    "committees/committees-current.yaml": "https://raw.githubusercontent.com/unitedstates/congress-legislators/main/committees-current.yaml",
    "committees/govtrack-119.xml": "https://raw.githubusercontent.com/govtrack/historical-committee-membership/main/119.xml",
    "votes/HSall_members.csv": "https://voteview.com/static/data/out/members/HSall_members.csv",
    "votes/H119_votes.csv": "https://voteview.com/static/data/out/votes/H119_votes.csv",
    "votes/S119_votes.csv": "https://voteview.com/static/data/out/votes/S119_votes.csv",
    "rosters/cbc_membership.html": "https://cbc.house.gov/membership/",
    "rosters/ndc_members.html": "https://newdemocratcoalition.house.gov/members",
    "rosters/psc_members.html": "https://problemsolverscaucus.house.gov/about/caucus-members.htm",
    "rosters/equality_119.html": "https://equality.house.gov/cec-announces-membership-119",
    "rosters/labor_home.html": "https://laborcaucus.house.gov/",
    "rosters/rsc_ballotpedia.html": "https://ballotpedia.org/Republican_Study_Committee",
    "rosters/hfc_wikipedia.html": "https://en.wikipedia.org/wiki/Freedom_Caucus",
    "rosters/labor_wikipedia.html": "https://en.wikipedia.org/wiki/Labor_Caucus_(United_States)",
    "ecmo/ecmo_reports.html": "https://cha.house.gov/eligible-congressional-member-organization-ecmo-reports",
    "crosscheck/civ_caucus_membership.json": "https://raw.githubusercontent.com/civdotiq/civ.iq/main/public/data/caucus-membership.json",
}


def fetch_one(rel: str, url: str) -> str:
    dest = RAW / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1000:
        return f"skip {rel} {dest.stat().st_size}"
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = resp.read()
        dest.write_bytes(data)
        return f"ok {rel} {len(data)}"
    except Exception as exc:  # noqa: BLE001
        return f"FAIL {rel} {exc}"


def main() -> None:
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(fetch_one, rel, url) for rel, url in FILES.items()]
        for fut in as_completed(futures):
            print(fut.result())


if __name__ == "__main__":
    main()
