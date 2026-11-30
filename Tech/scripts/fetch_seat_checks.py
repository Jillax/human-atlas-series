"""Retrieve organization-specific DOI evidence without using the order to score institutions."""
import hashlib
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from institution_composite import QUERIES, CACHE as TOPIC_CACHE, title_matches
ROOT = Path(__file__).resolve().parent / "cache_rankings"
CACHE = ROOT / "seat_checks"


def fetch(task):
    slug, name, term = task
    key = hashlib.sha256(f"{slug}|{name}|{term}".encode()).hexdigest()[:20]
    path = CACHE / slug / (key + ".json")
    if path.exists():
        return path
    params = {"query.title":term,"query.affiliation":name,
              "filter":"from-pub-date:1995-01-01,until-pub-date:2025-12-31,has-affiliation:true,type:journal-article",
              "rows":25,"select":"DOI,title,published,author"}
    for attempt in range(5):
        try:
            time.sleep(1.1)
            response = requests.get("https://api.crossref.org/works",params=params,timeout=45)
            response.raise_for_status()
            break
        except requests.RequestException:
            if attempt==4: raise
            time.sleep(3+attempt*4)
    rows = []
    for item in response.json()["message"]["items"]:
        rows.append([item["DOI"]," ".join(item.get("title",[])),item["published"]["date-parts"][0][0],
                     sorted({a["name"] for author in item.get("author",[]) for a in author.get("affiliation",[]) if a.get("name")})])
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(dict(name=name,term=term,url=response.url,records=rows),ensure_ascii=False),"utf8")
    return path


if __name__=="__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--gaps", action="store_true")
    args = parser.parse_args()
    ranks = json.loads((ROOT / "quant_top8_all72.json").read_bytes())
    tasks = [(slug,row["raw_name"],QUERIES[slug][0]) for slug,obj in ranks.items() for row in obj["top8"]]
    if args.gaps:
        from apply_quant_institutions import FIELDS_V5, institution_matcher, load_csrankings, rank_field
        meta = json.loads((ROOT/"openalex_inst_meta.json").read_bytes())
        recent = json.loads((ROOT/"openalex_recent_2016_2025.json").read_bytes())
        match = institution_matcher(meta)
        csr = load_csrankings()
        tasks = []
        for f in FIELDS_V5:
            rank_field(f,recent,meta,csr,match,audit_tasks=tasks)
        print(f"{len(tasks)} institution/topic searches", flush=True)
    if args.gaps:
        from collections import defaultdict
        groups = defaultdict(list)
        for task in tasks:
            groups[task[:2]].append(task)
        by_name = defaultdict(set)
        for iid, m in meta.items():
            by_name[m["display_name"]].add(iid)
        for (slug,name), queries in groups.items():
            disallowed = {r[0].lower() for i in range(len(QUERIES[slug]))
                          for r in json.loads((TOPIC_CACHE/f"{slug}_{i}.json").read_bytes())["records"]}
            seen = set()
            for task in queries:
                snapshot = json.loads(fetch(task).read_bytes())
                for doi,title,year,addresses in snapshot["records"]:
                    if doi.lower() not in disallowed and title_matches(title,task[2],slug):
                        if any(by_name[name] & match(addr) for addr in addresses):
                            seen.add(doi.lower())
                if len(seen)>=2:
                    break
    else:
        with ThreadPoolExecutor(1) as pool:
            list(pool.map(fetch,tasks))
