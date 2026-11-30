#!/usr/bin/env python3
"""
Refresh all 69 OpenAlex Track A caches (web/data/cache_60/*.json) and
1950-1991 Soviet deduplication slices (web/data/cache_soviet_60.json)
using strict anti-water-paper high-impact & real-citation filters:
  - 60 core slugs: Top 10% FWCI + cited_by_count > 50 + Elite Flagship Venues
    (fallback to Global Top 1% FWCI + cited_by_count > 50 if < 100 works,
     or Global Top 10% FWCI + cited_by_count > 30 if still < 50 works)
  - 9 V5 slugs: Global Top 1% FWCI + cited_by_count >= 50 (fallback Top 10% + > 30 if < 50)
"""

import json
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from fields_catalog_60 import FIELDS_60, GLOBAL_FLAGSHIPS, V as VENUE_PACKS
from fetch_v5_new_caches import NEW_V5_SPECS, USSR_CC_FILTER, USSR_REPUBLICS

BASE_URL = "https://api.openalex.org"
HEADERS = {"User-Agent": "GlobalTechAtlas72/5.0 (mailto:research@example.com)"}


def fetch_json(url: str, retries: int = 4) -> dict:
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(1.5 * (attempt + 1))


def q_group(flt: str, group_by: str, per_page: int = 200) -> tuple[int, list[dict]]:
    p = urllib.parse.urlencode({"filter": flt, "group_by": group_by, "per-page": per_page})
    d = fetch_json(f"{BASE_URL}/works?{p}")
    return d.get("meta", {}).get("count", 0), d.get("group_by", [])


def process_core_slug(cfg: dict) -> tuple[str, dict, int, dict]:
    slug = cfg["slug"]
    tf = cfg["topic_filter"]
    venues = list(dict.fromkeys(GLOBAL_FLAGSHIPS + VENUE_PACKS[cfg["venue_pack"]]))
    venue_str = "|".join(venues)

    flt = (
        f"publication_year:1950-2024,type:article|book-chapter,is_retracted:false,"
        f"citation_normalized_percentile.is_in_top_10_percent:true,cited_by_count:>50,"
        f"{tf},primary_location.source.id:{venue_str}"
    )
    total, c_groups = q_group(flt, "authorships.countries", 200)
    tier = "T1(Elite+Top10%+>50)"

    if total < 100:
        flt2 = (
            f"publication_year:1950-2024,type:article|book-chapter,is_retracted:false,"
            f"citation_normalized_percentile.is_in_top_1_percent:true,cited_by_count:>50,{tf}"
        )
        t2, cg2 = q_group(flt2, "authorships.countries", 200)
        if t2 > total:
            flt, total, c_groups = flt2, t2, cg2
            tier = "T2(GlobalTop1%+>50)"

    if total < 50:
        flt3 = (
            f"publication_year:1950-2024,type:article|book-chapter,is_retracted:false,"
            f"citation_normalized_percentile.is_in_top_10_percent:true,cited_by_count:>30,{tf}"
        )
        t3, cg3 = q_group(flt3, "authorships.countries", 200)
        if t3 > total:
            flt, total, c_groups = flt3, t3, cg3
            tier = "T3(GlobalTop10%+>30)"

    _, i_groups = q_group(flt, "authorships.institutions.id", 50)

    # Matching 1950-1991 Soviet slice for zero-double-counting deduplication
    w_flt = flt.replace("publication_year:1950-2024", "publication_year:1950-1991") + f",institutions.country_code:{USSR_CC_FILTER}"
    w_total, w_groups = q_group(w_flt, "institutions.country_code", 50)
    w_by_cc = {
        (g.get("key") or "").split("/")[-1].upper(): g["count"]
        for g in w_groups
        if (g.get("key") or "").split("/")[-1].upper() in USSR_REPUBLICS and g.get("count", 0) > 0
    }

    cache_obj = {
        "total": total,
        "tier": tier,
        "country_groups": c_groups,
        "type_groups": [],
        "inst_groups": i_groups,
    }
    return slug, cache_obj, w_total, w_by_cc


def process_v5_slug(spec: dict) -> tuple[str, dict, int, dict]:
    slug = spec["slug"]
    tf = spec["topic_filter"]
    mc = max(spec["min_cite"], 50)
    flt = (
        f"publication_year:1950-2024,type:article|book-chapter,is_retracted:false,"
        f"citation_normalized_percentile.is_in_top_1_percent:true,cited_by_count:>{mc},{tf}"
    )
    total, c_groups = q_group(flt, "authorships.countries", 200)
    tier = f"V5-T2(GlobalTop1%+>{mc})"
    if total < 50:
        flt3 = (
            f"publication_year:1950-2024,type:article|book-chapter,is_retracted:false,"
            f"citation_normalized_percentile.is_in_top_10_percent:true,cited_by_count:>30,{tf}"
        )
        t3, cg3 = q_group(flt3, "authorships.countries", 200)
        if t3 > total:
            flt, total, c_groups = flt3, t3, cg3
            tier = "V5-T3(GlobalTop10%+>30)"

    _, i_groups = q_group(flt, "authorships.institutions.id", 50)
    w_flt = flt.replace("publication_year:1950-2024", "publication_year:1950-1991") + f",institutions.country_code:{USSR_CC_FILTER}"
    w_total, w_groups = q_group(w_flt, "institutions.country_code", 50)
    w_by_cc = {
        (g.get("key") or "").split("/")[-1].upper(): g["count"]
        for g in w_groups
        if (g.get("key") or "").split("/")[-1].upper() in USSR_REPUBLICS and g.get("count", 0) > 0
    }
    cache_obj = {
        "total": total,
        "tier": tier,
        "country_groups": c_groups,
        "type_groups": [],
        "inst_groups": i_groups,
    }
    return slug, cache_obj, w_total, w_by_cc


def main():
    root = Path(__file__).resolve().parent.parent
    cdir = root / "web" / "data" / "cache_60"
    sov_path = root / "web" / "data" / "cache_soviet_60.json"
    sov_data = json.loads(sov_path.read_text(encoding="utf-8")) if sov_path.exists() else {}

    tasks = [("core", cfg) for cfg in FIELDS_60] + [("v5", spec) for spec in NEW_V5_SPECS]
    print(f"Refreshing {len(tasks)} OpenAlex Track A caches with anti-water-paper quality gates...", flush=True)

    done = 0
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = {}
        for kind, item in tasks:
            fn = process_core_slug if kind == "core" else process_v5_slug
            futs[pool.submit(fn, item)] = item["slug"]

        for fut in as_completed(futs):
            slug = futs[fut]
            done += 1
            try:
                s, cache_obj, w_total, w_by_cc = fut.result()
                (cdir / f"{s}.json").write_text(json.dumps(cache_obj, ensure_ascii=False), encoding="utf-8")
                if s in sov_data:
                    sov_data[s]["western_1950_1991_total"] = w_total
                    sov_data[s]["western_1950_1991_by_cc"] = w_by_cc
                else:
                    sov_data[s] = {
                        "western_1950_1991_total": w_total,
                        "western_1950_1991_by_cc": w_by_cc,
                        "soviet_flagship_cited10": 0,
                        "soviet_flagship_cited20": 0,
                    }
                top1 = cache_obj["country_groups"][0] if cache_obj["country_groups"] else {}
                cc1 = (top1.get("key") or "").split("/")[-1].upper()
                print(f"[{done:2d}/{len(tasks)}] {s:24s} total={cache_obj['total']:6d} | #1={cc1} | {cache_obj['tier']}", flush=True)
            except Exception as e:
                print(f"[{done:2d}/{len(tasks)}] ERROR {slug}: {e}", flush=True)

    sov_path.write_text(json.dumps(sov_data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Saved updated cache_60/*.json and cache_soviet_60.json", flush=True)


if __name__ == "__main__":
    main()
