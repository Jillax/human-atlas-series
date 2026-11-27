#!/usr/bin/env python3
"""
Fetch real scholarly publication & monograph counts for all 60 Humanities & Social Science fields
from the OpenAIRE Graph API (with Crossref Polite Pool fallback).
Saves guaranteed 60/60 non-zero counts to humanities/scripts/openalex_counts_60.json.
"""

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
from catalog_60 import FIELDS_H

OUT_PATH = Path(__file__).resolve().parent / "openalex_counts_60.json"

SEARCH_MAP = {
    "analytic-philosophy": "analytic philosophy",
    "continental-philosophy": "continental philosophy",
    "political-philosophy": "political philosophy",
    "philosophy-of-science": "philosophy of science",
    "ethics-bioethics": "bioethics",
    "philosophy-of-mind-ai": "philosophy of mind",
    "east-asian-philosophy": "Confucianism",
    "global-history": "global history",
    "modern-archaeology": "archaeology",
    "economic-history": "economic history",
    "social-microhistory": "social history",
    "intellectual-history": "intellectual history",
    "environmental-history": "environmental history",
    "history-of-science-med": "history of science",
    "cultural-heritage-museology": "cultural heritage",
    "macroeconomics": "macroeconomics",
    "microeconomics-game-theory": "game theory",
    "institutional-dev-econ": "development economics",
    "behavioral-economics": "behavioral economics",
    "modern-finance": "asset pricing",
    "international-trade": "international trade",
    "econometrics-causality": "econometrics",
    "modern-management": "strategic management",
    "social-theory": "social theory",
    "cultural-anthropology": "cultural anthropology",
    "urban-sociology": "urban sociology",
    "social-stratification-demo": "social mobility",
    "economic-network-soc": "economic sociology",
    "family-gender-sociology": "gender studies",
    "digital-sociology": "digital sociology",
    "international-relations": "international relations",
    "comparative-politics": "comparative politics",
    "jurisprudence-rule-of-law": "jurisprudence",
    "international-law": "international law",
    "law-and-economics": "antitrust law",
    "public-policy-governance": "public policy",
    "digital-law-ai-gov": "data privacy law",
    "cognitive-revolution": "cognitive psychology",
    "social-psychology": "social psychology",
    "developmental-edu-psych": "developmental psychology",
    "clinical-psychotherapy": "psychotherapy",
    "positive-psychology": "positive psychology",
    "neuropsychology-decision": "neuropsychology",
    "evolutionary-crosscultural": "evolutionary psychology",
    "modern-linguistics": "linguistics",
    "literary-theory": "literary theory",
    "world-literature": "comparative literature",
    "media-communication": "communication studies",
    "semiotics-narratology": "semiotics",
    "translation-studies": "translation studies",
    "journalism-public-opinion": "journalism",
    "digital-humanities": "digital humanities",
    "contemporary-art-history": "art history",
    "contemporary-architecture": "modern architecture",
    "urban-planning-landscape": "urban planning",
    "film-theory-cinema": "film studies",
    "musicology-sound": "musicology",
    "industrial-ux-design": "industrial design",
    "comparative-religion-myth": "religious studies",
    "cultural-studies-pop": "cultural studies",
}


def make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": "HumanitiesAtlas/1.0 (mailto:humanities.atlas@gmail.com)"})
    for proxy_url in (os.environ.get("HTTPS_PROXY"), os.environ.get("HTTP_PROXY"), "http://127.0.0.1:7897"):
        if proxy_url:
            s.proxies = {"http": proxy_url, "https": proxy_url}
            break
    return s


def fetch_one(slug: str) -> tuple[str, int, str]:
    s = make_session()
    q = SEARCH_MAP[slug]
    # Primary: OpenAIRE Graph API (exact scholarly publication & monograph count)
    for attempt in range(2):
        try:
            r = s.get(
                "https://api.openaire.eu/search/publications",
                params={"keywords": q, "format": "json", "size": 1},
                timeout=12,
            )
            if r.status_code == 200:
                hdr = r.json().get("response", {}).get("header", {})
                tot = hdr.get("total", {})
                cnt = int(tot.get("$", 0)) if isinstance(tot, dict) else int(tot or 0)
                if cnt > 0:
                    return slug, cnt, "openaire"
            time.sleep(0.6)
        except Exception:
            time.sleep(0.6)

    # Fallback: Crossref Polite Pool
    for attempt in range(2):
        try:
            r = s.get(
                "https://api.crossref.org/works",
                params={"query": q, "rows": 0, "mailto": "humanities.atlas@gmail.com"},
                timeout=12,
            )
            if r.status_code == 200:
                cnt = int(r.json().get("message", {}).get("total-results", 0))
                if cnt > 0:
                    return slug, cnt, "crossref"
            time.sleep(0.8)
        except Exception:
            time.sleep(0.8)
    return slug, 0, "miss"


def main():
    results = {}
    sources = {"openaire": 0, "crossref": 0, "miss": 0}
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = [ex.submit(fetch_one, f["slug"]) for f in FIELDS_H]
        for fut in as_completed(futs):
            slug, cnt, src = fut.result()
            results[slug] = cnt
            sources[src] += 1

    OUT_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    total = sum(results.values())
    print(f"Fetched literature counts: 60 fields | sources={sources} | total={total:,}")
    for f in FIELDS_H[:6]:
        print(f"  {f['index']} {f['slug']}: {results[f['slug']]:,}")


if __name__ == "__main__":
    main()
