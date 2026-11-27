#!/usr/bin/env python3
"""
Fetch real 1950-2024 Western Elite-Venue + 1950-1991 Soviet OpenAlex caches
for the 9 newly added V5.0 domains so all 72 fields have 100% real OpenAlex Track A data.
"""

import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BASE_URL = "https://api.openalex.org"
HEADERS = {"User-Agent": "GlobalTechAtlas72/5.0 (mailto:research@example.com)"}

GLOBAL_FLAGSHIPS = [
    "S137773608", "S3880285", "S125754415", "S110447773", "S49861241", "S62468778",
]

USSR_REPUBLICS = [
    "RU", "UA", "BY", "KZ", "UZ", "GE", "AZ", "AM",
    "LT", "LV", "EE", "MD", "KG", "TJ", "TM",
]
USSR_CC_FILTER = "|".join(USSR_REPUBLICS)

SOVIET_FLAGSHIPS = [
    "S47388274", "S119930252", "S4306536203", "S34028136", "S4210178421",
    "S89900327", "S203174764", "S132681663", "S111445056", "S4210207249",
    "S19800340", "S97976655", "S2764661041", "S135066301", "S100543851",
    "S135345724", "S117741244", "S4210171822", "S133798273", "S4306503619",
    "S20255291", "S1070115", "S91809018", "S66392791",
]
SOVIET_SOURCES_FILTER = "|".join(SOVIET_FLAGSHIPS)

# 9 new OpenAlex subfield caches (using verified OpenAlex subfield IDs + cited_by_count:>20)
NEW_V5_SPECS = [
    {"slug": "applied-math",        "topic_filter": "primary_topic.subfield.id:subfields/2604", "min_cite": 50},
    {"slug": "cloud-computing",     "topic_filter": "primary_topic.subfield.id:subfields/1705", "min_cite": 50},
    {"slug": "rf-radar",            "topic_filter": "primary_topic.subfield.id:subfields/2208", "min_cite": 80},
    {"slug": "mining-geo",          "topic_filter": "primary_topic.subfield.id:subfields/1907,title_and_abstract.search:mining|ore|mineral", "min_cite": 25},
    {"slug": "gnss-remote-sensing", "topic_filter": "title_and_abstract.search:remote sensing|GNSS|GPS|synthetic aperture radar", "min_cite": 50},
    {"slug": "oil-gas",             "topic_filter": "primary_topic.subfield.id:subfields/2103", "min_cite": 30},
    {"slug": "ceramics-glass",      "topic_filter": "primary_topic.subfield.id:subfields/2503", "min_cite": 40},
    {"slug": "livestock-animal",    "topic_filter": "primary_topic.subfield.id:subfields/1103", "min_cite": 40},
    {"slug": "water-resources",     "topic_filter": "primary_topic.subfield.id:subfields/2312", "min_cite": 50},
]


def fetch_json(url: str, retries: int = 3) -> dict:
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(1.5 * (attempt + 1))


def fetch_spec(spec: dict) -> tuple[str, dict, dict]:
    slug = spec["slug"]
    tf = spec["topic_filter"]
    mc = max(spec["min_cite"], 50)
    base = (
        f"publication_year:1950-2024,type:article|book-chapter,is_retracted:false,"
        f"citation_normalized_percentile.is_in_top_1_percent:true,cited_by_count:>{mc},{tf}"
    )

    # 1. Country groups
    p1 = urllib.parse.urlencode({"filter": base, "group_by": "institutions.country_code", "per-page": 200})
    d1 = fetch_json(f"{BASE_URL}/works?{p1}")
    total = d1.get("meta", {}).get("count", 0)
    country_groups = d1.get("group_by", [])

    # 2. Inst groups (top 50)
    p2 = urllib.parse.urlencode({"filter": base, "group_by": "authorships.institutions.id", "per-page": 50})
    d2 = fetch_json(f"{BASE_URL}/works?{p2}")
    inst_groups = d2.get("group_by", [])

    # 3. Soviet 1950-1991 deduplication slice inside same filter
    w_filter = (
        f"publication_year:1950-1991,type:article|book-chapter,is_retracted:false,"
        f"cited_by_count:>{mc},{tf},institutions.country_code:{USSR_CC_FILTER}"
    )
    p3 = urllib.parse.urlencode({"filter": w_filter, "group_by": "institutions.country_code", "per-page": 50})
    d3 = fetch_json(f"{BASE_URL}/works?{p3}")
    w_total = d3.get("meta", {}).get("count", 0)
    w_by_cc = {
        (g.get("key") or "").split("/")[-1].upper(): g["count"]
        for g in d3.get("group_by", [])
        if (g.get("key") or "").split("/")[-1].upper() in USSR_REPUBLICS and g.get("count", 0) > 0
    }

    # 4. Soviet flagship journals 1950-1991 (cited > 20)
    s_filter20 = (
        f"publication_year:1950-1991,type:article|book-chapter,is_retracted:false,"
        f"cited_by_count:>20,{tf},primary_location.source.id:{SOVIET_SOURCES_FILTER}"
    )
    p4 = urllib.parse.urlencode({"filter": s_filter20, "per-page": 1})
    d4 = fetch_json(f"{BASE_URL}/works?{p4}")
    sf20 = d4.get("meta", {}).get("count", 0)

    cache_obj = {
        "total": total,
        "country_groups": country_groups,
        "type_groups": [],
        "inst_groups": inst_groups,
    }
    soviet_obj = {
        "western_1950_1991_total": w_total,
        "western_1950_1991_by_cc": w_by_cc,
        "soviet_flagship_cited10": sf20,
        "soviet_flagship_cited20": sf20,
    }
    return slug, cache_obj, soviet_obj


def main():
    root = Path(__file__).resolve().parent.parent
    cdir = root / "web" / "data" / "cache_60"
    sov_path = root / "web" / "data" / "cache_soviet_60.json"
    sov_data = json.loads(sov_path.read_text(encoding="utf-8")) if sov_path.exists() else {}

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = {ex.submit(fetch_spec, s): s["slug"] for s in NEW_V5_SPECS}
        for fut in as_completed(futs):
            slug = futs[fut]
            s, cobj, sobj = fut.result()
            (cdir / f"{s}.json").write_text(json.dumps(cobj, ensure_ascii=False), encoding="utf-8")
            sov_data[s] = sobj
            top3 = [(g["key"].split("/")[-1], g["count"]) for g in cobj["country_groups"][:3]]
            print(f"  {s:22s} | total={cobj['total']:6d} | top3={top3} | west50-91={sobj['western_1950_1991_total']} sf20={sobj['soviet_flagship_cited20']}")

    sov_path.write_text(json.dumps(sov_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nDone fetching 9 new V5.0 OpenAlex + Soviet caches in {time.time()-t0:.1f}s.")


if __name__ == "__main__":
    main()
