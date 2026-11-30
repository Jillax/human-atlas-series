"""Retrieve held-out venue samples. Keep the request and DOI-level affiliations."""
import json
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "cache_rankings" / "review_venues"
VENUES = json.loads((ROOT / "institution_review_venues.json").read_bytes())


def fetch(item):
    slug, (issn, expected) = item
    path = CACHE / f"{slug}.json"
    if path.exists() and json.loads(path.read_bytes())["issn"] == issn:
        return
    params = {"filter":"from-pub-date:1995-01-01,until-pub-date:2025-12-31,has-affiliation:true,type:journal-article",
              "sort":"is-referenced-by-count","rows":400,"select":"DOI,title,container-title,published,author"}
    for attempt in range(4):
        try:
            time.sleep(1.1)
            response = requests.get(f"https://api.crossref.org/journals/{issn}/works",params=params,timeout=50)
            response.raise_for_status()
            break
        except requests.RequestException:
            if attempt==3: raise
            time.sleep(3+attempt*5)
    records = []
    for item in response.json()["message"]["items"]:
        records.append([item["DOI"]," ".join(item.get("title",[])),item["published"]["date-parts"][0][0],
                        sorted({a["name"] for author in item.get("author",[]) for a in author.get("affiliation",[]) if a.get("name")})])
    journal = item["container-title"][0] if records else ""
    path.write_text(json.dumps(dict(issn=issn,expected=expected,journal=journal,url=response.url,records=records),ensure_ascii=False),"utf8")


if __name__=="__main__":
    CACHE.mkdir(exist_ok=True)
    with ThreadPoolExecutor(1) as pool:
        list(pool.map(fetch,VENUES.items()))

