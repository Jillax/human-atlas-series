"""Freeze field-wide institution counts for the publication-volume eligibility check."""
import csv
import json
from collections import Counter
from datetime import datetime, timezone

import requests

from fetch_frontier_all import OUT, write_json


def main():
    target = OUT / "eligibility_counts"
    target.mkdir(exist_ok=True)
    specs = json.loads((OUT / "topic_broad" / "collection_config.json").read_bytes())
    eligible = Counter()
    with (OUT / "高校定榜_逐校与分项.csv").open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            if int(row["实际署名论文数"]) >= 20 and len(row["实际署名年份"].split()) >= 3:
                eligible[row["领域"]] += 1
    with requests.Session() as session:
        for slug, spec in sorted(specs.items(), key=lambda item: (eligible[item[1]["name"]], item[0])):
            manifest = json.loads((OUT / "topic_broad" / "snapshots" / (slug + ".json")).read_bytes())
            scope = manifest["filter"]
            path = target / (slug + ".json")
            if path.exists() and json.loads(path.read_bytes())["filter"] == scope:
                continue
            response = session.get("https://api.openalex.org/works", params={
                "filter": scope, "group_by": "authorships.institutions.id", "per_page": 200
            }, timeout=40)
            if response.status_code == 429:
                print("OpenAlex public allowance reached", flush=True)
                break
            response.raise_for_status()
            reply = response.json()
            write_json(path, {"filter": scope, "count": reply["meta"]["count"],
                              "retrieved_utc": datetime.now(timezone.utc).isoformat(), "groups": reply["group_by"]})
            print(slug, len(reply["group_by"]), flush=True)


if __name__ == "__main__":
    main()
