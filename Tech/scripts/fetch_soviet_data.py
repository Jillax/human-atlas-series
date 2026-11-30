#!/usr/bin/env python3
"""
Fetch real 1950-1991 Soviet scientific output from OpenAlex for all 60 fields:
  1. `western_1950_1991`: Exact 1950-1991 papers in Western elite venues from the 15
     former Soviet republics (RU, UA, BY, KZ, UZ, GE, AZ, AM, LT, LV, EE, MD, KG, TJ, TM)
     so we can cleanly transfer them to `SU` without double-counting modern republics.
  2. `soviet_flagships_1950_1991`: Influential 1950-1991 papers (cited > 10) published
     in Soviet Academy of Sciences flagship journals (JETP, Uspekhi, Sbornik, Doklady,
     Cosmic Research, Atomic Energy, Plasma Physics, Astronomy Reports, etc.) that were
     excluded by the Western-only venue whitelist.

Output: web/data/cache_soviet_60.json
"""

import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fields_catalog_60 import FIELDS_60, GLOBAL_FLAGSHIPS, V

BASE_URL = "https://api.openalex.org"
HEADERS = {"User-Agent": "GlobalTechAtlas60/4.1-Soviet (mailto:research@example.com)"}

USSR_REPUBLICS = [
    "RU", "UA", "BY", "KZ", "UZ", "GE", "AZ", "AM",
    "LT", "LV", "EE", "MD", "KG", "TJ", "TM",
]
USSR_CC_FILTER = "|".join(USSR_REPUBLICS)

# Verified OpenAlex Source IDs for Soviet Academy of Sciences flagship journals (1950-1991)
SOVIET_FLAGSHIPS = [
    "S47388274",    # Journal of Experimental and Theoretical Physics (JETP)
    "S119930252",   # JETP Letters
    "S4306536203",  # Zhur. Eksptl'. i Teoret. Fiz.
    "S34028136",    # Physics-Uspekhi
    "S4210178421",  # Soviet Physics Uspekhi
    "S89900327",    # Sbornik Mathematics
    "S203174764",   # Mathematics of the USSR-Sbornik
    "S132681663",   # Russian Mathematical Surveys
    "S111445056",   # Izvestiya Mathematics
    "S4210207249",  # Mathematics of the USSR-Izvestiya
    "S19800340",    # Doklady Mathematics
    "S97976655",    # Doklady Physics
    "S2764661041",  # Soviet Physics Doklady
    "S135066301",   # Theoretical and Mathematical Physics
    "S100543851",   # Cosmic Research
    "S135345724",   # Atomic Energy
    "S117741244",   # Plasma Physics Reports
    "S4210171822",  # Fizika Plazmy
    "S133798273",   # Astronomy Reports
    "S4306503619",  # Astronomicheskii Zhurnal
    "S20255291",    # Physics of Atomic Nuclei
    "S1070115",     # Physics of the Solid State
    "S91809018",    # Russian Chemical Reviews
    "S66392791",    # Semiconductors
]
SOVIET_SOURCES_FILTER = "|".join(SOVIET_FLAGSHIPS)


def fetch_json(url: str, retries: int = 3) -> dict:
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(1.2 * (attempt + 1))


def fetch_one_field(f: dict) -> tuple[str, dict]:
    slug = f["slug"]
    topic_filter = f["topic_filter"]
    venues = sorted(set(GLOBAL_FLAGSHIPS + V[f["venue_pack"]]))
    venue_filter = f"primary_location.source.id:{'|'.join(venues)}"

    # 1. Exact 1950-1991 Soviet republics inside existing Western elite venues
    w_filter = (
        f"publication_year:1950-1991,type:article|book-chapter,is_retracted:false,"
        f"cited_by_count:>20,{topic_filter},{venue_filter},"
        f"institutions.country_code:{USSR_CC_FILTER}"
    )
    params1 = urllib.parse.urlencode({
        "filter": w_filter,
        "group_by": "institutions.country_code",
        "per-page": 50,
    })
    d1 = fetch_json(f"{BASE_URL}/works?{params1}")
    w_total = d1.get("meta", {}).get("count", 0)
    w_by_cc = {}
    for g in d1.get("group_by", []):
        cc = (g.get("key") or "").split("/")[-1].upper()
        if cc in USSR_REPUBLICS and g.get("count", 0) > 0:
            w_by_cc[cc] = g["count"]

    # 2. Influential 1950-1991 papers in Soviet Academy flagship journals
    s_filter = (
        f"publication_year:1950-1991,type:article|book-chapter,is_retracted:false,"
        f"cited_by_count:>10,{topic_filter},"
        f"primary_location.source.id:{SOVIET_SOURCES_FILTER}"
    )
    params2 = urllib.parse.urlencode({
        "filter": s_filter,
        "per-page": 1,
    })
    d2 = fetch_json(f"{BASE_URL}/works?{params2}")
    s_flagship_cited10 = d2.get("meta", {}).get("count", 0)

    # Also check cited > 20 in Soviet flagship journals for strict apples-to-apples reference
    s_filter20 = (
        f"publication_year:1950-1991,type:article|book-chapter,is_retracted:false,"
        f"cited_by_count:>20,{topic_filter},"
        f"primary_location.source.id:{SOVIET_SOURCES_FILTER}"
    )
    params3 = urllib.parse.urlencode({
        "filter": s_filter20,
        "per-page": 1,
    })
    d3 = fetch_json(f"{BASE_URL}/works?{params3}")
    s_flagship_cited20 = d3.get("meta", {}).get("count", 0)

    return slug, {
        "western_1950_1991_total": w_total,
        "western_1950_1991_by_cc": w_by_cc,
        "soviet_flagship_cited10": s_flagship_cited10,
        "soviet_flagship_cited20": s_flagship_cited20,
    }


def main():
    root = Path(__file__).resolve().parent.parent
    out_path = root / "web" / "data" / "cache_soviet_60.json"

    results = {}
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(fetch_one_field, f): f["slug"] for f in FIELDS_60}
        done = 0
        for fut in as_completed(futs):
            slug = futs[fut]
            try:
                s, payload = fut.result()
                results[s] = payload
                done += 1
                if done % 10 == 0 or done == len(FIELDS_60):
                    print(f"Fetched {done}/{len(FIELDS_60)} fields ({time.time()-t0:.1f}s)")
            except Exception as e:
                print(f"ERROR on {slug}: {e}")
                results[slug] = {
                    "western_1950_1991_total": 0,
                    "western_1950_1991_by_cc": {},
                    "soviet_flagship_cited10": 0,
                    "soviet_flagship_cited20": 0,
                }

    out_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved {len(results)} fields to {out_path}")

    # Print top 20 fields by Soviet OpenAlex signal
    ranked = sorted(
        results.items(),
        key=lambda kv: kv[1]["western_1950_1991_total"] + kv[1]["soviet_flagship_cited10"],
        reverse=True,
    )
    print("\n=== Top 20 Fields by Real OpenAlex 1950-1991 Soviet Papers ===")
    for slug, v in ranked[:20]:
        print(
            f"  {slug:28s} | West50-91={v['western_1950_1991_total']:4d} | "
            f"SovFlag(>10)={v['soviet_flagship_cited10']:5d} | SovFlag(>20)={v['soviet_flagship_cited20']:4d}"
        )


if __name__ == "__main__":
    main()
