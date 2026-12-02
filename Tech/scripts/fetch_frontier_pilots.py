"""Fetch complete frozen OpenAlex pilot cohorts with a bounded public API budget."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import time

import requests

from frontier_ranking import cohort_filter

SCRIPTS = Path(__file__).resolve().parent
CACHE = SCRIPTS.parent / "output" / "frontier_ranking_pilot" / "snapshots"
CONFIG = SCRIPTS / "frontier_ranking_pilots.json"
SELECT = "id,doi,title,publication_year,cited_by_count,fwci,type,primary_location,authorships,is_authors_truncated"


def request(route, params):
    api_key = os.environ.get("OPENALEX_API_KEY")
    if api_key:
        params = {**params, "api_key": api_key}
    for attempt in range(4):
        try:
            response = requests.get("https://api.openalex.org/" + route, params=params, timeout=50)
        except requests.RequestException:
            if attempt == 3:
                raise RuntimeError(f"OpenAlex network request failed for {route}") from None
            time.sleep(attempt + 1)
            continue
        if response.status_code == 200:
            return response.json()
        if response.status_code == 429 or response.status_code < 500:
            raise RuntimeError(f"OpenAlex HTTP {response.status_code} for {route}") from None
        time.sleep(attempt + 1)
    raise RuntimeError(f"OpenAlex HTTP {response.status_code} for {route}") from None


def fetch(slug, config):
    target = CACHE / f"{slug}.jsonl"
    manifest_path = CACHE / f"{slug}.json"
    filters = cohort_filter(config)
    if target.exists() and manifest_path.exists():
        manifest = json.loads(manifest_path.read_bytes())
        if manifest["filter"] == filters:
            return manifest["rows"]

    started = datetime.now(timezone.utc).isoformat()
    partial_path = target.with_suffix(".partial")
    page_number = 1
    ids = set()
    count = None
    expanded = 0
    requests_made = 0
    with partial_path.open("w", encoding="utf-8") as output:
        while count is None or len(ids) < count:
            page = request("works", {"filter": filters, "select": SELECT, "per_page": 200,
                                     "page": page_number, "sort": "publication_date:asc"})
            meta = page["meta"]
            requests_made += 1
            if count is None:
                count = meta["count"]
                if not 0 < count <= 3000:
                    raise ValueError(f"{slug}: cohort of {count} outside the pilot budget")
            for work in page["results"]:
                if work["id"] in ids:
                    raise ValueError(f"Duplicate work across pages: {work['id']}")
                if work["is_authors_truncated"]:
                    work_id = work["id"].rsplit("/", 1)[-1]
                    if not re.fullmatch(r"W[0-9]+", work_id):
                        raise ValueError(f"Unexpected work ID: {work_id}")
                    work = request(f"works/{work_id}", {"select": SELECT})
                    expanded += 1
                    if expanded > 25 or len(work["authorships"]) >= 5000:
                        raise ValueError(f"{slug}: authorship expansion exceeds validated limits")
                # Keep institution metadata carried in the authorship, not author PII.
                work["authorships"] = [
                    {"institutions": a["institutions"], "affiliations": [
                        item["institution_ids"] for item in a.get("affiliations", [])
                    ]}
                    for a in work["authorships"]
                ]
                ids.add(work["id"])
                output.write(json.dumps(work, ensure_ascii=False) + "\n")
            if len(ids) > count or meta["count"] != count or not page["results"]:
                raise ValueError(f"{slug}: live cohort changed during pagination")
            page_number += 1
    if len(ids) != count:
        raise ValueError(f"{slug}: downloaded {len(ids)} work IDs, expected {count}")
    partial_path.replace(target)
    manifest = {"filter": filters, "rows": count, "pages": requests_made, "expanded_authorships": expanded,
                "retrieval_started_utc": started, "retrieval_finished_utc": datetime.now(timezone.utc).isoformat()}
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return count


if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    for slug, config in json.loads(CONFIG.read_bytes()).items():
        print(slug, fetch(slug, config), flush=True)

