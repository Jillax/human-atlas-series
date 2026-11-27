#!/usr/bin/env python3
"""
Fetch real 1950-2025 OpenAlex high-impact scholarly works (articles, books, book-chapters; cited_by_count:>15)
by author institution country_code for all 60 Humanities & Social Science fields.
Saves clean, auditable raw JSON caches to humanities/web/data/cache_60/<slug>.json.
"""

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
from catalog_60 import FIELDS_H

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
CACHE_DIR = ROOT / "web" / "data" / "cache_60"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

API_KEY = os.environ.get("OPENALEX_API_KEY", "AzsOghZekjkTmaqfmZPnTJ").strip()
PROXIES = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}
HEADERS = {"User-Agent": "HumanitiesAtlas/2.0 (mailto:research@example.org)"}

# Manual surgical overrides to remove any noisy auto-matched topics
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


def fetch_one(slug: str, topic_ids: list[str]) -> tuple[str, int, int, str]:
    s = requests.Session()
    s.headers.update(HEADERS)
    s.proxies = PROXIES

    tids_str = "|".join(topic_ids)
    # 1950-2025 articles + books + book-chapters, non-retracted, cited > 15
    flt = (
        f"publication_year:1950-2025,"
        f"type:article|book|book-chapter,"
        f"is_retracted:false,"
        f"cited_by_count:>15,"
        f"topics.id:{tids_str}"
    )

    for attempt in range(4):
        try:
            r = s.get(
                "https://api.openalex.org/works",
                params={
                    "filter": flt,
                    "group_by": "authorships.institutions.country_code",
                    "per-page": 100,
                    "api_key": API_KEY,
                },
                timeout=25,
            )
            if r.status_code == 200:
                d = r.json()
                total = int(d.get("meta", {}).get("count", 0))
                raw_groups = d.get("group_by", [])
                country_groups = []
                for g in raw_groups:
                    k = (g.get("key") or "").split("/")[-1].upper()
                    cnt = int(g.get("count", 0))
                    if len(k) == 2 and k != "UK" and cnt > 0:
                        country_groups.append({"cc": k, "count": cnt})
                    elif k == "UK" and cnt > 0:
                        country_groups.append({"cc": "GB", "count": cnt})

                # Also fetch total works (all citations) for KPI display
                r_all = s.get(
                    "https://api.openalex.org/works",
                    params={
                        "filter": f"publication_year:1950-2025,type:article|book|book-chapter,is_retracted:false,topics.id:{tids_str}",
                        "per-page": 1,
                        "api_key": API_KEY,
                    },
                    timeout=15,
                )
                total_all = total
                if r_all.status_code == 200:
                    total_all = int(r_all.json().get("meta", {}).get("count", total))

                payload = {
                    "slug": slug,
                    "topic_ids": topic_ids,
                    "window": "1950-2025",
                    "filter": flt,
                    "total_all_works": total_all,
                    "total_cited15": total,
                    "country_groups": country_groups,
                }
                (CACHE_DIR / f"{slug}.json").write_text(
                    json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
                )
                gsum = sum(x["count"] for x in country_groups)
                top3 = ", ".join(
                    f"{x['cc']}:{x['count']*100/max(gsum,1):.1f}%" for x in country_groups[:3]
                )
                return slug, total_all, total, top3
            elif r.status_code == 429:
                time.sleep(1.5 * (attempt + 1))
            else:
                time.sleep(0.8 * (attempt + 1))
        except Exception:
            time.sleep(1.0 * (attempt + 1))
    return slug, 0, 0, "FAILED"


def main():
    topic_map = json.loads((SCRIPTS_DIR / "openalex_topics_60.json").read_text(encoding="utf-8"))
    tasks = []
    for cfg in FIELDS_H:
        slug = cfg["slug"]
        if slug in TOPIC_OVERRIDES:
            tids = TOPIC_OVERRIDES[slug]
        else:
            tids = [x["id"] for x in topic_map.get(slug, [])[:3]]
        tasks.append((cfg["index"], slug, tids))

    results = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(fetch_one, slug, tids): (idx, slug) for idx, slug, tids in tasks}
        for fut in as_completed(futs):
            idx, slug = futs[fut]
            _, tot_all, tot_c15, top3 = fut.result()
            results[slug] = (idx, tot_all, tot_c15, top3)

    ok = 0
    for idx, slug, _ in tasks:
        _, tot_all, tot_c15, top3 = results[slug]
        if tot_c15 > 0:
            ok += 1
        print(f"{idx} {slug:28s} | all={tot_all:>9,} | c>15={tot_c15:>7,} | {top3}")
    print(f"\nDone: {ok}/60 fields cached to {CACHE_DIR}")


if __name__ == "__main__":
    main()
