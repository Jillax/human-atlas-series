#!/usr/bin/env python3
"""1950-1991 Soviet-republic slice for the 36 fields in cache_96_new.

Same filter as fetch_soviet_humanities.py. Output is cache_soviet_96.json.
The four traditional strengths called out in the task book are printed first.
"""

from __future__ import annotations

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

from catalog_96 import NEW_36_FIELDS

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / "web" / "data" / "cache_96_new"
OUT_PATH = ROOT / "web" / "data" / "cache_soviet_96.json"

API_KEY = os.environ.get("OPENALEX_API_KEY", "").strip()
PROXIES = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}
HEADERS = {"User-Agent": "HumanitiesAtlas/96-Soviet (mailto:research@example.org)"}

USSR_REPUBLICS = [
    "RU", "UA", "BY", "KZ", "UZ", "GE", "AZ", "AM",
    "LT", "LV", "EE", "MD", "KG", "TJ", "TM",
]
USSR_CC_FILTER = "|".join(USSR_REPUBLICS)
FOCUS = [
    "formal-logic",
    "classics-ancient-history",
    "theatre-dance-performing-arts",
    "geopolitics-strategic-studies",
]


def fetch_one(slug: str) -> tuple[str, dict]:
    cache_file = CACHE_DIR / f"{slug}.json"
    empty = {"soviet_1950_1991_total": 0, "soviet_1950_1991_by_cc": {}, "soviet_all_1950_1991": 0}
    if not cache_file.exists():
        return slug, empty
    meta = json.loads(cache_file.read_text(encoding="utf-8"))
    topic_ids = meta.get("topic_ids") or []
    if not topic_ids:
        return slug, empty
    tids = "|".join(topic_ids)
    s = requests.Session()
    s.headers.update(HEADERS)
    s.proxies = PROXIES
    flt_c15 = (
        "publication_year:1950-1991,type:article|book|book-chapter,is_retracted:false,"
        f"cited_by_count:>15,topics.id:{tids},authorships.institutions.country_code:{USSR_CC_FILTER}"
    )
    flt_all = (
        "publication_year:1950-1991,type:article|book|book-chapter,is_retracted:false,"
        f"topics.id:{tids},authorships.institutions.country_code:{USSR_CC_FILTER}"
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
            if r1.status_code != 200:
                time.sleep(1.2 * (attempt + 1))
                continue
            d1 = r1.json()
            total_c15 = int((d1.get("meta") or {}).get("count") or 0)
            by_cc = {}
            for g in d1.get("group_by") or []:
                cc = (g.get("key") or "").split("/")[-1].upper()
                cnt = int(g.get("count") or 0)
                if cc in USSR_REPUBLICS and cnt > 0:
                    by_cc[cc] = cnt
            r2 = s.get(
                "https://api.openalex.org/works",
                params={"filter": flt_all, "per-page": 1, "api_key": API_KEY},
                timeout=15,
            )
            total_all = total_c15
            if r2.status_code == 200:
                total_all = int((r2.json().get("meta") or {}).get("count") or total_c15)
            return slug, {
                "soviet_1950_1991_total": total_c15,
                "soviet_1950_1991_by_cc": by_cc,
                "soviet_all_1950_1991": total_all,
                "focus_school": slug in FOCUS,
            }
        except Exception:
            time.sleep(1.0 * (attempt + 1))
    return slug, empty


def main() -> None:
    results = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(fetch_one, f["slug"]): f["slug"] for f in NEW_36_FIELDS}
        for fut in as_completed(futs):
            slug, payload = fut.result()
            results[slug] = payload
            print(
                f"{slug:36s} c>15={payload['soviet_1950_1991_total']:5d} all={payload['soviet_all_1950_1991']:6d}",
                flush=True,
            )
    OUT_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nFocus schools:")
    for slug in FOCUS:
        v = results.get(slug, {})
        print(f"  {slug}: {v}")


if __name__ == "__main__":
    main()
