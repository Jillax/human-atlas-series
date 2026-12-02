"""Freeze year-stratified OpenAlex works, preserving selection probabilities and provenance."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from hashlib import sha256
import gzip
import json
import os
from pathlib import Path
import time

import requests

from fetch_frontier_pilots import SELECT
from frontier_ranking import cohort_filter, short_id

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "frontier_ranking_72"
PARTS = OUT / "strata"
LIMIT = 400
YEARS = range(2021, 2026)


def api(route, params):
    key = os.environ.get("OPENALEX_API_KEY")
    if not key and os.environ.get("OPENALEX_ALLOW_PUBLIC_API") != "1":
        raise RuntimeError("Missing OpenAlex API key")
    params = {**params, "api_key": key} if key else params
    for attempt in range(8):
        try:
            r = requests.get("https://api.openalex.org/" + route, params=params, timeout=(12, 45))
        except requests.RequestException:
            time.sleep(min(20, 2 ** attempt))
            continue
        if r.ok:
            try:
                return r.json()
            except requests.JSONDecodeError:
                time.sleep(min(10, 2 ** attempt))
                continue
        if r.status_code == 429 and float(r.headers.get("X-RateLimit-Remaining-USD","1")) < .001:
            raise RuntimeError("Daily OpenAlex allowance exhausted")
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(min(60, max(5, int(r.headers.get("Retry-After") or 2 ** attempt))))
            continue
        raise RuntimeError(f"OpenAlex HTTP {r.status_code} for {route}")
    raise RuntimeError("OpenAlex transient request failed after retries")


def compact(work):
    if work.get("is_authors_truncated"):
        work = api("works/" + short_id(work["id"]), {"select": SELECT})
    unresolved = bool(work.get("is_authors_truncated") or len(work["authorships"]) >= 5000)
    work["authorships_unresolved"] = unresolved
    work["is_authors_truncated"] = False
    authors = [] if unresolved else work["authorships"]
    work["authorships"] = [
        {"institutions": [{k: inst.get(k) for k in ("id","display_name","country_code","type","ror")}
                           for inst in a["institutions"]], "affiliations": [
                               f["institution_ids"] for f in a.get("affiliations", [])]}
        for a in authors]
    source = (work.get("primary_location") or {}).get("source") or {}
    work["primary_location"] = {"source": {k: source.get(k) for k in ("id","type")}}
    return work


def write_json(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
    tmp.replace(path)


def collect(slug, cfg, out=OUT, limit=LIMIT, refresh_counts=False):
    base = cohort_filter(cfg)
    target = out / "snapshots" / (slug + ".jsonl.gz")
    manifest = target.parent / (slug + ".json")
    if target.exists() and manifest.exists() and json.loads(manifest.read_bytes())["filter"] == base:
        return
    pilot = ROOT / "output" / "frontier_ranking_pilot" / "snapshots" / (slug + ".json")
    if pilot.exists():
        meta = json.loads(pilot.read_bytes())
        if base == meta["filter"]:
            raw = pilot.with_suffix(".jsonl").read_bytes()
            if len(raw.splitlines()) != meta["rows"]:
                raise ValueError(f"{slug}: damaged pilot snapshot")
            tmp = target.with_suffix(".tmp")
            tmp.write_bytes(gzip.compress(raw))
            tmp.replace(target)
            write_json(manifest, dict(meta, population=meta["rows"], design="census",
                                      sha256_uncompressed=sha256(raw).hexdigest()))
            print(slug,"verified complete cohort",meta["rows"],flush=True)
            return
    folder = out / "strata" / slug
    folder.mkdir(parents=True, exist_ok=True)
    counts = folder / "counts.json"
    if not refresh_counts and counts.exists() and json.loads(counts.read_bytes())["filter"] == base:
        populations = json.loads(counts.read_bytes())["population"]
    else:
        data = api("works", {"filter":base,"group_by":"publication_year"})
        populations = {row["key"]:row["count"] for row in data["group_by"]}
        if sum(populations.values()) != data["meta"]["count"]:
            raise ValueError(f"Annual counts do not reconcile for {slug}")
        write_json(counts, {"filter":base, "population":populations})
    strata = []
    digest = sha256()
    target = out / "snapshots" / (slug + ".jsonl.gz")
    for year in YEARS:
        n = populations.get(str(year), 0)
        size = min(n, limit)
        seed = 14000 + int(cfg["index"]) * 10 + year - 2020
        scope = base.replace("publication_year:2021-2025", f"publication_year:{year}", 1)
        spec = {"filter":scope,"population":n,"observed":size,"seed":seed if size<n else None}
        tag = sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:12]
        path = folder / f"{year}-{tag}.jsonl.gz"
        if not path.exists():
            rows = []
            params = {"filter": scope, "select": SELECT, "per_page": min(200, size)}
            if size < n:
                for page in range(1, (size + 199) // 200 + 1):
                    data = api("works", {**params, "sample": size, "seed": seed, "page": page})
                    rows.extend(data["results"])
            elif size and os.environ.get("OPENALEX_API_KEY"):
                cursor = "*"
                while cursor and len(rows) < size:
                    data = api("works", {**params, "cursor": cursor})
                    if data["meta"]["count"] != n:
                        raise ValueError(f"{slug} {year}: annual population changed")
                    if not data["results"]:
                        break
                    rows.extend(data["results"])
                    cursor = data["meta"].get("next_cursor")
            elif size:
                for page in range(1, (size + 199) // 200 + 1):
                    data = api("works", {**params, "page": page, "sort": "publication_date:asc"})
                    if data["meta"]["count"] != n:
                        raise ValueError(f"{slug} {year}: annual population changed")
                    rows.extend(data["results"])
            if any(work["publication_year"] != year for work in rows):
                raise ValueError(f"{slug}: unexpected year")
            if len(rows)!=size or len({w["id"] for w in rows})!=size:
                raise ValueError(f"{slug} {year}: expected {size} distinct works, found {len(rows)}")
            tmp = path.with_suffix(".tmp")
            with gzip.open(tmp, "wt", encoding="utf8") as stream:
                for work in rows:
                    w = compact(work)
                    w["sampling_weight"] = n / size
                    stream.write(json.dumps(w, ensure_ascii=False, separators=(",",":"))+"\n")
            tmp.replace(path)
        strata.append((spec,path))
    tmp = target.with_suffix(".tmp")
    with gzip.open(tmp,"wb") as combined:
        for _,path in strata:
            with gzip.open(path,"rb") as stream:
                for line in stream:
                    combined.write(line)
                    digest.update(line)
    tmp.replace(target)
    observed = sum(s["observed"] for s,_ in strata)
    population = sum(populations.values())
    write_json(target.parent/(slug+".json"), {"filter":base,"rows":observed,
               "population":population, "design":"census" if observed==population else "year_stratified_sample",
               "sha256_uncompressed":digest.hexdigest(),"strata":[s for s,_ in strata],
               "finished_utc":datetime.now(timezone.utc).isoformat()})
    print(slug,observed,population,flush=True)


def main():
    (OUT/"snapshots").mkdir(parents=True,exist_ok=True)
    config_path = OUT / "collection_config.json"
    cfg = json.loads(config_path.read_bytes())
    errors = {}
    with ThreadPoolExecutor(5) as pool:
        jobs = {pool.submit(collect,slug,spec):slug for slug,spec in cfg.items()}
        for job in as_completed(jobs):
            try:
                job.result()
            except Exception as exc:
                errors[jobs[job]] = type(exc).__name__ + ": " + str(exc)
                print("ERROR",jobs[job],errors[jobs[job]],flush=True)
    write_json(OUT/"collection_errors.json",errors)
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
