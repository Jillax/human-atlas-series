"""Collect an unrestricted topic frame to check title-search and venue-frame omissions."""
import argparse
import gzip
import json
import os
from datetime import datetime, timezone
from hashlib import sha256
from concurrent.futures import ThreadPoolExecutor, as_completed

from fetch_frontier_all import OUT, SELECT, api, collect, compact, write_json
from frontier_ranking import cohort_filter
from validate_frontier_topics import prepare

BROAD = OUT / "topic_broad"

# Preserve the field distinctions where a single OpenAlex topic is too general.
# The titles of these clusters are recorded in the resulting configuration.
EXTRA = {
    "nuclear-fusion": ["T10346", "T10592"],
    "packaging-power-semi": ["T10460", "T10361", "T10558"],
    "semiconductors": ["T10323", "T10363", "T10187"],
    "silicon-photonics": ["T10299", "T10767", "T11429"],
}


def collect_public_sample(slug, spec, size=200):
    scope = cohort_filter(spec)
    target = BROAD / "snapshots" / (slug + ".jsonl.gz")
    manifest = target.parent / (slug + ".json")
    if target.exists() and manifest.exists():
        saved = json.loads(manifest.read_bytes())
        if saved["filter"] == scope and saved["rows"] >= min(size, saved["population"]):
            return
    seed = 49312 + int(spec["index"])
    count = api("works", {"filter": scope, "select": "id", "per_page": 1})["meta"]["count"]
    target_count = min(count, size)
    params = {"filter": scope, "select": SELECT, "per_page": min(size, 200)}
    if count > size:
        params.update(sample=size, seed=seed)
    records = []
    for page in range(1, (target_count + 199) // 200 + 1):
        records.extend(api("works", {**params, "page":page})["results"])
    if len(records) != min(count, size) or len({w["id"] for w in records}) != len(records):
        raise ValueError(f"{slug}: returned count changed")
    rows = []
    for work in records:
        row = compact(work)
        row["sampling_weight"] = count / len(records)
        rows.append(row)
    raw = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode("utf8")
    tmp = target.with_suffix(".tmp")
    tmp.write_bytes(gzip.compress(raw))
    tmp.replace(target)
    write_json(manifest, {"filter": scope, "rows": len(rows), "population": count,
                          "design": "uniform_sample" if count > size else "census",
                          "seed": seed if count > size else None, "sha256_uncompressed": sha256(raw).hexdigest(),
                          "finished_utc": datetime.now(timezone.utc).isoformat()})
    print(slug, len(rows), count, flush=True)


def collect_field(slug, spec):
    if os.environ.get("OPENALEX_API_KEY"):
        collect(slug, spec, out=BROAD, limit=400, refresh_counts=True)
    else:
        collect_public_sample(slug, spec)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deepen", action="store_true")
    mode = parser.parse_args()
    base = prepare()
    topic_names = {r["id"].rsplit("/", 1)[-1]: r["display_name"]
                   for r in json.loads((OUT / "topic_catalog.json").read_bytes())}
    config = {}
    for slug, spec in base.items():
        row = {k:v for k,v in spec.items() if k != "source_ids"}
        if slug in EXTRA:
            row["topics"] = EXTRA[slug]
            row["topic_labels"] = [topic_names[t] for t in EXTRA[slug]]
        config[slug] = row
    selected = {
        "mathematics":1000, "packaging-power-semi":600, "aero-engines":600, "high-speed-rail":600,
        "ai-ml":600, "semiconductors":600, "rare-earths":600, "photolithography":600,
        "rf-radar":600, "software-systems":600, "metrology-horology":600,
    }
    if mode.deepen:
        config["mathematics"].update(topic_level="subfield", topic_value="2602|2607|2608",
                                     topic_labels=["Algebra and Number Theory","Discrete Mathematics and Combinatorics",
                                                   "Geometry and Topology"])
    (BROAD / "snapshots").mkdir(parents=True, exist_ok=True)
    errors = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        tasks = ({pool.submit(collect_public_sample, slug, config[slug], size): slug
                  for slug, size in selected.items()} if mode.deepen else
                 {pool.submit(collect_field, slug, spec): slug for slug, spec in config.items()})
        for future in as_completed(tasks):
            try:
                future.result()
            except (ValueError, RuntimeError) as error:
                slug = tasks[future]
                errors[slug] = str(error)
                print("ERROR", slug, str(error), flush=True)
    if mode.deepen and "mathematics" in errors:
        config["mathematics"] = {k:v for k,v in base["mathematics"].items() if k != "source_ids"}
    write_json(BROAD / "collection_config.json", config)
    error_file = "depth_errors.json" if mode.deepen else "errors.json"
    write_json(BROAD / error_file, errors)
    if errors and not mode.deepen:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

