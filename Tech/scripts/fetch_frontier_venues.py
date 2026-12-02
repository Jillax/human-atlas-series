"""Measure recent selected-venue work in a separate frame for sampled fields."""
from concurrent.futures import ThreadPoolExecutor
import gzip
from hashlib import sha256
import json
from fetch_frontier_all import api, compact, OUT, SELECT, write_json
from frontier_ranking import cohort_filter

def fetch(item):
    slug,cfg = item
    src = OUT/"snapshots"/(slug+".json")
    if not src.exists() or json.loads(src.read_bytes())["design"] == "census":
        return
    folder = OUT/"recent_venues"
    scope = cohort_filter(cfg).replace("2021-2025","2023-2025").replace(
        "source.type:journal|conference", "source.type:" + ("conference" if cfg["paradigm"]=="B" else "journal"))
    scope += ",primary_location.source.id:" + "|".join(sorted(cfg["venues"]))
    target = folder/(slug+".json.gz")
    if target.exists():
        with gzip.open(target,"rt",encoding="utf8") as f:
            if json.load(f)["filter"] == scope:
                return
    p={"filter":scope,"select":SELECT,"per_page":200,"sort":"publication_date:asc"}
    first=api("works",p)
    n=first["meta"]["count"]
    limit=400
    seed=30000+int(cfg["index"])
    if n<=limit:
        rows=list(first["results"])
        if n>200:
            rows.extend(api("works",{**p,"page":2})["results"])
    else:
        p.pop("sort")
        rows=[]
        for page in (1,2):
            rows.extend(api("works",{**p,"sample":limit,"seed":seed,"page":page})["results"])
    if len(rows)!=min(n,limit) or len({w["id"] for w in rows})!=len(rows):
        raise ValueError("Venue cohort does not reconcile")
    works=[compact(w) for w in rows]
    for w in works:
        w["sampling_weight"]=n/len(works)
    tmp=target.with_suffix(".tmp")
    with gzip.open(tmp,"wt",encoding="utf8") as f:
        json.dump({"filter":scope,"population":n,"seed":seed if n>limit else None,"works":works},f,ensure_ascii=False)
    tmp.replace(target)
    print(slug,len(works),n,flush=True)

if __name__=="__main__":
    (OUT/"recent_venues").mkdir(exist_ok=True)
    config=json.loads((OUT/"collection_config.json").read_bytes())
    def safe(item):
        try:
            fetch(item)
        except Exception as exc:
            print("ERROR",item[0],str(exc),flush=True)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(safe,config.items()))
