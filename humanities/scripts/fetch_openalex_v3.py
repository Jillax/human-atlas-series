#!/usr/bin/env python3
"""
Fetch OpenAlex V3.1 Anti-Junk & Canonical-Impact real data for all 60 Humanities & Social Science fields.
Saves 1950-2025 raw country counts to humanities/web/data/cache_60_v3/<slug>.json.

Four-layer CWTS Leiden-aligned anti-junk filters (eliminates predatory/local self-citation journals):
  1. articles : type:article, primary_location.source.is_core:true,
                citation_normalized_percentile.is_in_top_10_percent:true, is_paratext:false
  2. books    : type:book|book-chapter,
                citation_normalized_percentile.is_in_top_10_percent:true, is_paratext:false
  3. non_en   : language:!en, type:article|book|book-chapter,
                citation_normalized_percentile.is_in_top_10_percent:true, is_paratext:false
  4. top1pct  : type:article|book|book-chapter,
                citation_normalized_percentile.is_in_top_1_percent:true, is_paratext:false
                (captures paradigm-defining masters/works independent of formal prizes)
"""

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
from catalog_60 import FIELDS_H
from build_humanities_data import FIELD_PROFILES

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
CACHE_V3_DIR = ROOT / "web" / "data" / "cache_60_v3"
CACHE_V3_DIR.mkdir(parents=True, exist_ok=True)
CACHE_V2_DIR = ROOT / "web" / "data" / "cache_60"

API_KEY = os.environ.get("OPENALEX_API_KEY", "").strip()
PROXIES = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}
HEADERS = {"User-Agent": "HumanitiesAtlas/3.1 (mailto:research@example.org)"}

TOPIC_OVERRIDES = {
    "analytic-philosophy": ["T11477", "T13558"],
    "philosophy-of-science": ["T13558", "T10778", "T10258"],
    "philosophy-of-mind-ai": ["T11997", "T10258"],
    "ethics-bioethics": ["T10297", "T14307"],
    "economic-history": ["T10605", "T13897"],
    "intellectual-history": ["T12777", "T13153"],
    "international-trade": ["T10128", "T14180"],
    "comparative-politics": ["T10108", "T10070"],
    "evolutionary-crosscultural": ["T11118", "T11454"],
    "contemporary-architecture": ["T12188", "T13133", "T14191"],
    "cultural-studies-pop": ["T12942", "T13303"],
}


def fetch_group_by(s: requests.Session, flt: str) -> tuple[int, list[dict]]:
    for attempt in range(5):
        try:
            r = s.get(
                "https://api.openalex.org/works",
                params={
                    "filter": flt,
                    "group_by": "authorships.institutions.country_code",
                    "per-page": 100,
                    "api_key": API_KEY,
                },
                timeout=30,
            )
            if r.status_code == 200:
                d = r.json()
                total = int(d.get("meta", {}).get("count", 0))
                country_groups = []
                for g in d.get("group_by", []):
                    k = (g.get("key") or "").split("/")[-1].upper()
                    cnt = int(g.get("count", 0))
                    if len(k) == 2 and k != "UK" and cnt > 0:
                        country_groups.append({"cc": k, "count": cnt})
                    elif k == "UK" and cnt > 0:
                        country_groups.append({"cc": "GB", "count": cnt})
                country_groups.sort(key=lambda x: x["count"], reverse=True)
                return total, country_groups
            elif r.status_code == 429:
                time.sleep(1.5 * (attempt + 1))
            else:
                time.sleep(0.8 * (attempt + 1))
        except Exception:
            time.sleep(1.2 * (attempt + 1))
    return 0, []


def fetch_field_v31(slug: str, topic_ids: list[str], force: bool = False) -> tuple[str, bool, str]:
    out_p = CACHE_V3_DIR / f"{slug}.json"
    if not force and out_p.exists():
        try:
            existing = json.loads(out_p.read_text(encoding="utf-8"))
            if existing.get("version") == "3.1" and existing.get("articles_groups") and existing.get("top1pct_groups"):
                return slug, True, "cached"
        except Exception:
            pass

    profile = FIELD_PROFILES.get(slug, "balanced")
    tids_str = "|".join(topic_ids)

    s = requests.Session()
    s.headers.update(HEADERS)
    s.proxies = PROXIES

    total_all_works = 0
    v2_p = CACHE_V2_DIR / f"{slug}.json"
    if v2_p.exists():
        try:
            total_all_works = int(json.loads(v2_p.read_text(encoding="utf-8")).get("total_all_works", 0))
        except Exception:
            pass

    base = f"publication_year:1950-2025,is_retracted:false,is_paratext:false,topics.id:{tids_str}"

    # 1. CWTS Core Journals Top 10%
    art_tot, art_grp = fetch_group_by(
        s, f"{base},type:article,primary_location.source.is_core:true,citation_normalized_percentile.is_in_top_10_percent:true"
    )
    # 2. Scholarly Books & Monographs Top 10%
    book_tot, book_grp = fetch_group_by(
        s, f"{base},type:book|book-chapter,citation_normalized_percentile.is_in_top_10_percent:true"
    )
    # 3. Non-English High-Impact Scholarship Top 10% (CWTS is_core to block local predatory journals)
    non_en_tot, non_en_grp = fetch_group_by(
        s, f"{base},type:article|book|book-chapter,language:!en,primary_location.source.is_core:true,citation_normalized_percentile.is_in_top_10_percent:true"
    )
    # 4. Paradigm-Defining Canonical Top 1% (CWTS is_core to block local self-citing journals)
    top1_tot, top1_grp = fetch_group_by(
        s, f"{base},type:article|book|book-chapter,primary_location.source.is_core:true,citation_normalized_percentile.is_in_top_1_percent:true"
    )

    if not art_grp:
        return slug, False, f"FAILED(art=0, book={book_tot}, top1={top1_tot})"

    payload = {
        "version": "3.1",
        "slug": slug,
        "profile": profile,
        "topic_ids": topic_ids,
        "window": "1950-2025",
        "total_all_works": total_all_works,
        "articles_total": art_tot,
        "articles_groups": art_grp,
        "books_total": book_tot,
        "books_groups": book_grp,
        "non_en_total": non_en_tot,
        "non_en_groups": non_en_grp,
        "top1pct_total": top1_tot,
        "top1pct_groups": top1_grp,
    }
    out_p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return slug, True, f"art_core10={art_tot:,} book10={book_tot:,} non_en10={non_en_tot:,} top1%={top1_tot:,}"


def main():
    if not API_KEY:
        raise SystemExit("ERROR: OPENALEX_API_KEY env var is not set.")
    topic_map = json.loads((SCRIPTS_DIR / "openalex_topics_60.json").read_text(encoding="utf-8"))
    tasks = []
    for cfg in FIELDS_H:
        slug = cfg["slug"]
        tids = TOPIC_OVERRIDES.get(slug) or [x["id"] for x in topic_map.get(slug, [])[:3]]
        tasks.append((cfg["index"], slug, tids))

    print("Starting OpenAlex V3.1 anti-junk fetch (CWTS is_core + Top 10% + Top 1% canon)...")
    ok_cnt = 0
    failed = []
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = {ex.submit(fetch_field_v31, slug, tids, False): (idx, slug, tids) for idx, slug, tids in tasks}
        for fut in as_completed(futs):
            idx, slug, tids = futs[fut]
            _, ok, msg = fut.result()
            if ok:
                ok_cnt += 1
                print(f"[{ok_cnt:>2}/60] OK: {slug:28s} | {msg}")
            else:
                failed.append((idx, slug, tids))
                print(f"  RETRY QUEUED: {slug:28s} | {msg}")

    # Sequential retry pass for any rate-limited fields
    if failed:
        print(f"\nRetrying {len(failed)} fields sequentially...")
        for idx, slug, tids in failed:
            time.sleep(1.0)
            _, ok, msg = fetch_field_v31(slug, tids, True)
            if ok:
                ok_cnt += 1
                print(f"[{ok_cnt:>2}/60] RETRY OK: {slug:28s} | {msg}")
            else:
                print(f"  STILL FAILED: {slug:28s} | {msg}")

    print(f"\nV3.1 Cache complete: {ok_cnt}/60 fields in {CACHE_V3_DIR}")


if __name__ == "__main__":
    main()
