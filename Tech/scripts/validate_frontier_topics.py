"""Cross-check all 72 fields with OpenAlex topics and an independent venue-defined core."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path

from fetch_frontier_all import OUT, api, collect, write_json
from frontier_ranking import cohort_filter, short_id

CORE = OUT / "topic_core"
SCRIPTS = Path(__file__).parent
def prepare():
    primary = json.loads((OUT/"collection_config.json").read_bytes())
    ids = {short_id(x["id"]):x["display_name"] for x in json.loads((OUT/"topic_catalog.json").read_bytes())}
    definitions = [line.split() for line in (SCRIPTS/"frontier_validation_topics.txt").read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    if set(primary)!={slug for slug,*_ in definitions} or len(definitions)!=72:
        raise ValueError("Incomplete reviewed topic mapping")
    cfg = {}
    for slug,*topics in definitions:
        row = primary[slug]
        spec = {k:row[k] for k in ("index","name","paradigm","venues")}
        if ":" in topics[0]:
            level,num = topics[0].split(":")
            spec.update(topic_level=level,topic_value=num)
        else:
            spec.update(topics=topics, topic_labels=[ids[i] for i in topics])
        spec.update(work_types=["article","conference-paper"],source_ids=sorted(spec["venues"]))
        cfg[slug]=spec
    (CORE/"snapshots").mkdir(parents=True,exist_ok=True)
    write_json(CORE/"collection_config.json",cfg)
    return cfg

def run(slug,cfg):
    broad = {k:v for k,v in cfg.items() if k!="source_ids"}
    f = cohort_filter(broad)
    dest = CORE/"global_checks"/(slug+".json")
    if not dest.exists():
        data=api("works",{"filter":f+",citation_normalized_percentile.is_in_top_10_percent:true",
                          "group_by":"authorships.institutions.id","per_page":100})
        write_json(dest,{"filter":f+",citation_normalized_percentile.is_in_top_10_percent:true",
                         "count":data["meta"]["count"],"groups":data["group_by"]})
    try:
        collect(slug, cfg, out=CORE, limit=1000)
    except ValueError:
        collect(slug, cfg, out=CORE, limit=1000, refresh_counts=True)

if __name__=="__main__":
    cfg=prepare()
    (CORE/"global_checks").mkdir(exist_ok=True)
    errors={}
    with ThreadPoolExecutor(6) as pool:
        jobs={pool.submit(run,s,c):s for s,c in cfg.items()}
        for job in as_completed(jobs):
            try:
                job.result()
            except Exception as exc:
                errors[jobs[job]]=str(exc)
                print("ERROR",jobs[job],str(exc),flush=True)
    write_json(CORE/"errors.json",errors)
    if errors:
        raise SystemExit(1)
