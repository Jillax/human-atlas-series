#!/usr/bin/env python3
"""
Fetch real Top 50 global academic institutions (universities + independent research institutes
such as CNRS, EHESS, Max Planck, CASS, NBER) for all 60 Humanities & Social Science fields
using OpenAlex CWTS Core Top-10% works.
Saves to humanities/web/data/cache_60_institutions.json.
"""

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
from catalog_60 import FIELDS_H
from fetch_openalex_v3 import TOPIC_OVERRIDES, HEADERS, PROXIES

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
OUT_PATH = ROOT / "web" / "data" / "cache_60_institutions.json"
API_KEY = os.environ.get("OPENALEX_API_KEY", "").strip()


def fetch_inst_countries(inst_ids: list[str]) -> dict[str, tuple[str, str]]:
    """Batch-resolve OpenAlex institution IDs (I...) -> (display_name, country_code)."""
    s = requests.Session()
    s.headers.update(HEADERS)
    s.proxies = PROXIES
    mapping: dict[str, tuple[str, str]] = {}
    chunk_size = 50
    for i in range(0, len(inst_ids), chunk_size):
        chunk = inst_ids[i:i + chunk_size]
        flt = "openalex:" + "|".join(chunk)
        for attempt in range(4):
            try:
                r = s.get(
                    "https://api.openalex.org/institutions",
                    params={
                        "filter": flt,
                        "select": "id,display_name,country_code",
                        "per-page": 100,
                        "api_key": API_KEY,
                    },
                    timeout=20,
                )
                if r.status_code == 200:
                    for inst in r.json().get("results", []):
                        iid = inst["id"].split("/")[-1]
                        cc = (inst.get("country_code") or "").upper()
                        if cc == "UK":
                            cc = "GB"
                        mapping[iid] = (inst.get("display_name", iid), cc)
                    break
                time.sleep(1.0 * (attempt + 1))
            except Exception:
                time.sleep(1.0 * (attempt + 1))
    return mapping


def fetch_top50_for_field(slug: str, topic_ids: list[str]) -> tuple[str, list[dict]]:
    s = requests.Session()
    s.headers.update(HEADERS)
    s.proxies = PROXIES
    tids_str = "|".join(topic_ids)
    flt = (
        f"publication_year:1950-2025,is_retracted:false,is_paratext:false,"
        f"type:article|book|book-chapter,primary_location.source.is_core:true,"
        f"citation_normalized_percentile.is_in_top_10_percent:true,topics.id:{tids_str}"
    )
    for attempt in range(5):
        try:
            r = s.get(
                "https://api.openalex.org/works",
                params={
                    "filter": flt,
                    "group_by": "authorships.institutions.id",
                    "per-page": 60,
                    "api_key": API_KEY,
                },
                timeout=30,
            )
            if r.status_code == 200:
                rows = []
                for g in r.json().get("group_by", []):
                    k = (g.get("key") or "").split("/")[-1]
                    if k.startswith("I") and int(g.get("count", 0)) > 0:
                        rows.append({
                            "id": k,
                            "name": g.get("key_display_name", k),
                            "count": int(g["count"]),
                        })
                    if len(rows) >= 50:
                        break
                return slug, rows
            time.sleep(1.2 * (attempt + 1))
        except Exception:
            time.sleep(1.2 * (attempt + 1))
    return slug, []


def main():
    if not API_KEY:
        raise SystemExit("ERROR: OPENALEX_API_KEY env var is not set.")
    topic_map = json.loads((SCRIPTS_DIR / "openalex_topics_60.json").read_text(encoding="utf-8"))
    tasks = [
        (cfg["slug"], TOPIC_OVERRIDES.get(cfg["slug"]) or [x["id"] for x in topic_map.get(cfg["slug"], [])[:3]])
        for cfg in FIELDS_H
    ]

    raw_by_slug: dict[str, list[dict]] = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(fetch_top50_for_field, slug, tids): slug for slug, tids in tasks}
        for fut in as_completed(futs):
            slug, rows = fut.result()
            raw_by_slug[slug] = rows

    # Batch-resolve all unique institution IDs -> country_code
    all_ids = sorted({row["id"] for rows in raw_by_slug.values() for row in rows})
    print(f"Resolving country codes for {len(all_ids)} unique global institutions...")
    id_to_meta = fetch_inst_countries(all_ids)

    out = {}
    ok = 0
    for slug, _ in tasks:
        rows = raw_by_slug.get(slug, [])
        enriched_rows = []
        for idx, row in enumerate(rows, start=1):
            name, cc = id_to_meta.get(row["id"], (row["name"], ""))
            if len(cc) == 2:
                enriched_rows.append({
                    "rank": idx,
                    "id": row["id"],
                    "name": name,
                    "cc": cc,
                    "count": row["count"],
                })
        if enriched_rows:
            ok += 1
        out[slug] = enriched_rows

    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved Top-50 institution cache for {ok}/60 fields -> {OUT_PATH}")
    for sl in ("continental-philosophy", "microeconomics-game-theory", "east-asian-philosophy"):
        top5 = [(x["name"][:28], x["cc"], x["count"]) for x in out.get(sl, [])[:5]]
        print(f"  {sl}: {top5}")


if __name__ == "__main__":
    main()
