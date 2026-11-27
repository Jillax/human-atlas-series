#!/usr/bin/env python3
"""
Fetch exact 1950-1991 OpenAlex high-impact scholarly works (articles, books, book-chapters;
cited_by_count:>15) from the 15 former Soviet republics for all 60 Humanities & Social Science
fields, using the exact topic_ids in web/data/cache_60/<slug>.json.

This allows zero-double-counting transfer of 1950-1991 Soviet scholarly output from modern
post-Soviet republic codes (RU, UA, EE, etc.) to historical `SU` (苏联 1950-1991).

Output: humanities/web/data/cache_soviet_60.json
"""

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
from catalog_60 import FIELDS_H

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / "web" / "data" / "cache_60"
OUT_PATH = ROOT / "web" / "data" / "cache_soviet_60.json"

API_KEY = os.environ.get("OPENALEX_API_KEY", "AzsOghZekjkTmaqfmZPnTJ").strip()
PROXIES = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}
HEADERS = {"User-Agent": "HumanitiesAtlas/2.1-Soviet (mailto:research@example.org)"}

USSR_REPUBLICS = [
    "RU", "UA", "BY", "KZ", "UZ", "GE", "AZ", "AM",
    "LT", "LV", "EE", "MD", "KG", "TJ", "TM",
]
USSR_CC_FILTER = "|".join(USSR_REPUBLICS)


def fetch_one(slug: str) -> tuple[str, dict]:
    cache_file = CACHE_DIR / f"{slug}.json"
    if not cache_file.exists():
        return slug, {"soviet_1950_1991_total": 0, "soviet_1950_1991_by_cc": {}, "soviet_all_1950_1991": 0}

    meta = json.loads(cache_file.read_text(encoding="utf-8"))
    topic_ids = meta.get("topic_ids", [])
    if not topic_ids:
        return slug, {"soviet_1950_1991_total": 0, "soviet_1950_1991_by_cc": {}, "soviet_all_1950_1991": 0}

    tids_str = "|".join(topic_ids)
    s = requests.Session()
    s.headers.update(HEADERS)
    s.proxies = PROXIES

    # Exact subset of cache_60 filter restricted to 1950-1991 & 15 USSR republics
    flt_c15 = (
        f"publication_year:1950-1991,"
        f"type:article|book|book-chapter,"
        f"is_retracted:false,"
        f"cited_by_count:>15,"
        f"topics.id:{tids_str},"
        f"authorships.institutions.country_code:{USSR_CC_FILTER}"
    )
    # Also fetch all-citations 1950-1991 Soviet works in this topic for reference
    flt_all = (
        f"publication_year:1950-1991,"
        f"type:article|book|book-chapter,"
        f"is_retracted:false,"
        f"topics.id:{tids_str},"
        f"authorships.institutions.country_code:{USSR_CC_FILTER}"
    )

    for attempt in range(4):
        try:
            r1 = s.get(
                "https://api.openalex.org/works",
                params={
                    "filter": flt_c15,
                    "group_by": "authorships.institutions.country_code",
                    "per-page": 50,
                    "api_key": API_KEY,
                },
                timeout=25,
            )
            if r1.status_code == 200:
                d1 = r1.json()
                total_c15 = int(d1.get("meta", {}).get("count", 0))
                by_cc = {}
                for g in d1.get("group_by", []):
                    cc = (g.get("key") or "").split("/")[-1].upper()
                    cnt = int(g.get("count", 0))
                    if cc in USSR_REPUBLICS and cnt > 0:
                        by_cc[cc] = cnt

                r2 = s.get(
                    "https://api.openalex.org/works",
                    params={
                        "filter": flt_all,
                        "per-page": 1,
                        "api_key": API_KEY,
                    },
                    timeout=15,
                )
                total_all = total_c15
                if r2.status_code == 200:
                    total_all = int(r2.json().get("meta", {}).get("count", total_c15))

                return slug, {
                    "soviet_1950_1991_total": total_c15,
                    "soviet_1950_1991_by_cc": by_cc,
                    "soviet_all_1950_1991": total_all,
                }
            elif r1.status_code == 429:
                time.sleep(1.5 * (attempt + 1))
            else:
                time.sleep(0.8 * (attempt + 1))
        except Exception:
            time.sleep(1.0 * (attempt + 1))

    return slug, {"soviet_1950_1991_total": 0, "soviet_1950_1991_by_cc": {}, "soviet_all_1950_1991": 0}


def main():
    t0 = time.time()
    results = {}
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = {ex.submit(fetch_one, cfg["slug"]): cfg["slug"] for cfg in FIELDS_H}
        done = 0
        for fut in as_completed(futs):
            slug, payload = fut.result()
            results[slug] = payload
            done += 1
            if done % 15 == 0 or done == len(FIELDS_H):
                print(f"Fetched {done}/{len(FIELDS_H)} fields ({time.time() - t0:.1f}s)")

    OUT_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved {len(results)} fields to {OUT_PATH}")

    ranked = sorted(
        results.items(),
        key=lambda kv: (kv[1]["soviet_1950_1991_total"], kv[1]["soviet_all_1950_1991"]),
        reverse=True,
    )
    print("\n=== Top 20 Humanities Fields by OpenAlex 1950-1991 Soviet Works ===")
    for slug, v in ranked[:20]:
        print(
            f"  {slug:28s} | c>15={v['soviet_1950_1991_total']:4d} | all50-91={v['soviet_all_1950_1991']:5d} | {v['soviet_1950_1991_by_cc']}"
        )


if __name__ == "__main__":
    main()
