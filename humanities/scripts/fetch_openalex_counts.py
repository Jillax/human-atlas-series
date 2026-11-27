#!/usr/bin/env python3
"""
Fetch real 1950-2025 scholarly literature counts (journal articles & monographs)
from Crossref REST API (free, no daily IP cap) for all 60 Humanities & Social Science fields.
Saves results to humanities/scripts/openalex_counts_60.json.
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
    "analytic-philosophy": "analytic philosophy epistemology",
    "continental-philosophy": "continental philosophy phenomenology deconstruction",
    "political-philosophy": "political philosophy justice",
    "philosophy-of-science": "philosophy of science",
    "ethics-bioethics": "bioethics moral philosophy",
    "philosophy-of-mind-ai": "philosophy of mind consciousness",
    "east-asian-philosophy": "Confucianism Chinese philosophy",
    "global-history": "global history world history",
    "modern-archaeology": "archaeology excavation",
    "economic-history": "economic history",
    "social-microhistory": "social history microhistory",
    "intellectual-history": "intellectual history",
    "environmental-history": "environmental history",
    "history-of-science-med": "history of science medicine",
    "cultural-heritage-museology": "cultural heritage museology",
    "macroeconomics": "macroeconomics monetary policy",
    "microeconomics-game-theory": "microeconomics game theory",
    "institutional-dev-econ": "development economics institutional",
    "behavioral-economics": "behavioral economics",
    "modern-finance": "asset pricing financial markets",
    "international-trade": "international trade",
    "econometrics-causality": "econometrics causal inference",
    "modern-management": "strategic management",
    "social-theory": "social theory critical theory",
    "cultural-anthropology": "cultural anthropology ethnography",
    "urban-sociology": "urban sociology",
    "social-stratification-demo": "social stratification mobility",
    "economic-network-soc": "economic sociology social networks",
    "family-gender-sociology": "sociology of family gender",
    "digital-sociology": "digital sociology network society",
    "international-relations": "international relations",
    "comparative-politics": "comparative politics",
    "jurisprudence-rule-of-law": "jurisprudence rule of law",
    "international-law": "international law arbitration",
    "law-and-economics": "law and economics antitrust",
    "public-policy-governance": "public policy governance",
    "digital-law-ai-gov": "data privacy law algorithmic governance",
    "cognitive-revolution": "cognitive psychology",
    "social-psychology": "social psychology",
    "developmental-edu-psych": "developmental psychology",
    "clinical-psychotherapy": "clinical psychology psychotherapy",
    "positive-psychology": "positive psychology well-being",
    "neuropsychology-decision": "neuropsychology decision making",
    "evolutionary-crosscultural": "evolutionary psychology",
    "modern-linguistics": "linguistics generative grammar",
    "literary-theory": "literary theory criticism",
    "world-literature": "comparative literature world literature",
    "media-communication": "media studies communication theory",
    "semiotics-narratology": "semiotics narratology",
    "translation-studies": "translation studies",
    "journalism-public-opinion": "journalism public opinion",
    "digital-humanities": "digital humanities",
    "contemporary-art-history": "contemporary art history",
    "contemporary-architecture": "modern architecture contemporary",
    "urban-planning-landscape": "urban planning landscape architecture",
    "film-theory-cinema": "film theory cinema studies",
    "musicology-sound": "musicology ethnomusicology",
    "industrial-ux-design": "industrial design interaction design",
    "comparative-religion-myth": "comparative religion mythology",
    "cultural-studies-pop": "cultural studies popular culture",
}


def make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": "HumanitiesAtlas/1.0 (mailto:research@example.org)"})
    for proxy_url in (os.environ.get("HTTPS_PROXY"), os.environ.get("HTTP_PROXY"), "http://127.0.0.1:7897"):
        if proxy_url:
            s.proxies = {"http": proxy_url, "https": proxy_url}
            break
    return s


def fetch_one(slug: str) -> tuple[str, int]:
    s = make_session()
    q = SEARCH_MAP[slug]
    url = "https://api.crossref.org/works"
    params = {
        "query.title": q,
        "filter": "from-pub-date:1950,until-pub-date:2025",
        "rows": 0,
    }
    for attempt in range(3):
        try:
            r = s.get(url, params=params, timeout=15)
            if r.status_code == 200:
                cnt = int(r.json().get("message", {}).get("total-results", 0))
                if cnt > 0:
                    return slug, cnt
            time.sleep(0.5 * (attempt + 1))
        except Exception:
            time.sleep(0.5 * (attempt + 1))
    return slug, 0


def main():
    results = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(fetch_one, f["slug"]) for f in FIELDS_H]
        for fut in as_completed(futs):
            slug, cnt = fut.result()
            results[slug] = cnt

    OUT_PATH.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    ok = sum(1 for v in results.values() if v > 0)
    zeros = [k for k, v in results.items() if v == 0]
    total = sum(results.values())
    print(f"Fetched Crossref 1950-2025 counts: {ok}/60 ok | zeros={len(zeros)} | total={total:,}")
    for f in FIELDS_H[:6]:
        print(f"  {f['index']} {f['slug']}: {results[f['slug']]:,}")


if __name__ == "__main__":
    main()
