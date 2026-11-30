from pathlib import Path
from fetch_openalex_96 import API_KEY
import concurrent.futures
import json
import re
import time
import requests

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "web/data/atlas_fields.json"
CUTOFF = "2026-11-29"
terms = (ROOT / "scripts/atlas_search_terms.txt").read_text(encoding="utf-8-sig").splitlines()
fields = []
for line in (ROOT / "FIELD_CLASSIFICATION.md").read_text(encoding="utf-8-sig").splitlines():
    if line.startswith("## "):
        cluster = line[3:]
    if line.startswith("### "):
        group = line.split(". ", 1)[1]
    match = re.fullmatch(r"- (\d{3})\s+(.+)", line)
    if match:
        index, name = match.groups()
        fields.append(dict(id=index, name=name, cluster=cluster, group=group, terms=terms[int(index)-1]))
assert len(terms) == len(fields) == 153
previous = {row["id"]: row for row in json.loads(DATA.read_text(encoding="utf-8"))} if DATA.exists() else {}

def read_api(url, params=None):
    for attempt in range(30):
        try:
            with requests.Session() as session:
                session.trust_env = False
                response = session.get(url, params=params, headers={"Authorization": f"Bearer {API_KEY}"}, timeout=30)
            if response.status_code == 429:
                info = response.json()
                if info.get("reason") == "daily_budget":
                    raise RuntimeError("OpenAlex daily budget exhausted")
                time.sleep(max(5, min(305, info.get("retryAfter", 30))))
                continue
            response.raise_for_status()
            return response.json()
        except requests.RequestException:
            if attempt >= 4:
                raise
            time.sleep(3 * (attempt + 1))
    raise RuntimeError("OpenAlex rate limit persisted")

def fetch(field):
    expression = " OR ".join(f'"{word}"' for word in field["terms"].split("|"))
    params = {"filter": f"from_publication_date:1950-01-01,to_publication_date:{CUTOFF},title.search:{expression}", "group_by": "authorships.institutions.country_code", "per_page": 200}
    url = requests.Request("GET", "https://api.openalex.org/works", params=params).prepare().url
    cached = previous.get(field["id"], {})
    if cached.get("source") == url and cached.get("countries"):
        countries = cached["countries"]
    else:
        groups = read_api(url)["group_by"]
        countries = {g["key"].split("/")[-1].upper(): g["count"] for g in groups
                     if g["count"] > 0 and re.fullmatch(r"[A-Za-z]{2}", g["key"].split("/")[-1])}
    if cached.get("source") == url and cached.get("examples"):
        examples = cached["examples"]
    else:
        works = read_api("https://api.openalex.org/works", {
            "filter": params["filter"], "sort": "cited_by_count:desc", "per_page": 8,
            "select": "id,doi,display_name,publication_year,authorships"
        })["results"]
        examples = []
        for work in works:
            authors = work["authorships"]
            codes = sorted({inst["country_code"] for author in authors for inst in author["institutions"] if inst.get("country_code")})
            examples.append({"title": work["display_name"], "year": work["publication_year"],
                             "author": authors[0]["author"]["display_name"] if authors else "",
                             "codes": codes, "url": work["doi"] or work["id"]})
    return dict(field, source=url, countries=countries, examples=examples)

if __name__ == "__main__":
    rows = dict(previous)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for row in pool.map(fetch, fields):
            rows[row["id"]] = row
            temp = DATA.with_suffix(".tmp")
            temp.write_text(json.dumps([rows[k] for k in sorted(rows)], ensure_ascii=False),encoding="utf-8")
            temp.replace(DATA)
    assert len(rows) == 153 and all(row["countries"] and row["examples"] for row in rows.values())
