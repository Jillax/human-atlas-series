"""Save per-query Crossref records for reproducible institution comparisons."""
import json
import time
from urllib.parse import parse_qs, urlparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

import requests

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "cache_rankings" / "crossref_topics"
QUERIES = json.loads((ROOT / "crossref_field_queries.json").read_bytes())


def fetch(task, *, directory=CACHE, order="relevance", offset=0):
    slug, idx, query = task
    path = directory / f"{slug}_{idx}.json"
    params = {"query.title": query, "filter": "from-pub-date:2016-01-01,until-pub-date:2025-12-31,has-affiliation:true,type:journal-article",
              "sort": order, "rows": 250, "select": "DOI,title,author,published,is-referenced-by-count"}
    if offset:
        params["offset"] = offset
    if path.exists():
        stored_url = json.loads(path.read_bytes())["request"]
        stored = parse_qs(urlparse(stored_url).query)
        if stored == {key: [str(value)] for key, value in params.items()}:
            return
    for attempt in range(5):
        try:
            time.sleep(1.1)
            response = requests.get("https://api.crossref.org/works", params=params, timeout=60)
            response.raise_for_status()
            break
        except requests.RequestException:
            if attempt == 4:
                raise
            time.sleep(4 * (attempt + 1))
    records = []
    for item in response.json()["message"]["items"]:
        affiliations = sorted({a["name"] for author in item.get("author", [])
                               for a in author.get("affiliation", []) if a.get("name")})
        records.append([item["DOI"], " ".join(item.get("title", [])), item["published"]["date-parts"][0][0],
                        item["is-referenced-by-count"], affiliations])
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({"request": response.url, "date": response.headers.get("Date"), "records": records}, ensure_ascii=False), encoding="utf8")
    tmp.replace(path)


if __name__ == "__main__":
    import argparse
    from functools import partial
    parser = argparse.ArgumentParser()
    parser.add_argument("--validation", action="store_true")
    parser.add_argument("--next-page", action="store_true")
    args = parser.parse_args()
    validation = args.validation
    directory = CACHE.parent / "review_topics" if validation else CACHE
    if args.next_page:
        directory = CACHE.parent / "review_continuation"
    directory.mkdir(exist_ok=True)
    run = partial(fetch, directory=directory, order="is-referenced-by-count" if validation else "relevance", offset=250 if args.next_page else 0)
    with ThreadPoolExecutor(1) as pool:
        list(pool.map(run, ((slug, i, query) for slug, queries in QUERIES.items() for i, query in enumerate(queries))))

