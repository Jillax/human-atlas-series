"""Resolve OpenAlex source IDs and count reviewable bibliographic cohorts."""
import json
import os
from pathlib import Path
import re
from concurrent.futures import ThreadPoolExecutor

import requests

from fields_catalog_v5 import FIELDS_V5
from frontier_ranking import cohort_filter

SCRIPTS = Path(__file__).resolve().parent
OUT = SCRIPTS.parent / "output" / "frontier_ranking_72"
KEY = os.environ.get("OPENALEX_API_KEY")

B = set("ai-ml cv-graphics software-systems cloud-computing industrial-software hpc cybersecurity robotics".split())
A = set("""mathematics particle-nuclear condensed-matter astronomy quantum-tech optics-photonics
metrology-horology applied-math oceanography nuclear-fusion organic-inorganic-chem analytical-physical-chem
nanotech gene-editing bioinformatics oncology immunology-id neuroscience climate-meteorology
geology-seismology polar-water crop-science""".split())

# Conference search strings and patterns for ID resolution. Keep only run-level
# OpenAlex sources typed as conferences, then save their titles for review.
CONFERENCES = {
    "ai-ml": [("Neural Information Processing Systems",r"Neural Information Processing Systems"),("International Conference on Machine Learning",r"International Conference on Machine Learning"),("International Conference on Learning Representations",r"International Conference on Learning Representations"),("Association for Computational Linguistics",r"Annual Meeting.*Association for Computational Linguistics")],
    "cv-graphics":[("Computer Vision and Pattern Recognition",r"Computer Vision and Pattern Recognition"),("International Conference on Computer Vision",r"Conference on Computer Vision"),("SIGGRAPH",r"SIGGRAPH")],
    "software-systems":[("Operating Systems Design and Implementation",r"Operating Systems Design and Implementation"),("Symposium on Operating Systems Principles",r"Symposium on Operating Systems Principles"),("International Conference on Software Engineering",r"International Conference on Software Engineering")],
    "cloud-computing":[("Networked Systems Design and Implementation",r"Networked Systems Design and Implementation"),("ACM Symposium on Cloud Computing",r"Symposium on Cloud Computing"),("IEEE International Conference on Cloud Computing",r"IEEE.*Conference on Cloud Computing")],
    "industrial-software":[("Design Automation Conference",r"Design Automation Conference"),("International Conference on Computer-Aided Design",r"International Conference on Computer.Aided Design")],
    "hpc":[("High Performance Computing Networking Storage and Analysis",r"High Performance Computing.*Networking.*Storage"),("International Conference on Supercomputing",r"International Conference on Supercomputing"),("IEEE International Parallel and Distributed Processing Symposium",r"Parallel and Distributed Processing Symposium")],
    "cybersecurity":[("IEEE Symposium on Security and Privacy",r"Symposium on Security and Privacy"),("Computer and Communications Security",r"Computer and Communications Security"),("USENIX Security Symposium",r"USENIX Security")],
    "robotics":[("International Conference on Robotics and Automation",r"Conference on Robotics and Automation"),("Intelligent Robots and Systems",r"Intelligent Robots and Systems"),("Robotics Science and Systems",r"Robotics: Science and Systems")],
}

def request(route, params):
    params = dict(params)
    if KEY:
        params["api_key"] = KEY
    try:
        response = requests.get("https://api.openalex.org/" + route, params=params, timeout=30)
    except requests.RequestException:
        return {"error":"network"}
    if not response.ok:
        return {"error":response.status_code}
    return response.json()

def lookup(item):
    term, pattern = item
    data = request("sources", {"search":term,"select":"id,display_name,type,works_count","per_page":15})
    hits = [row for row in data.get("results",[]) if row["type"]=="conference" and re.search(pattern,row["display_name"],re.I)]
    return hits[:3]

def main():
    OUT.mkdir(exist_ok=True)
    sources_path = OUT/"verified_issns.json"
    conf_path = OUT/"verified_conferences.json"
    counts_path = OUT/"scope_counts.json"
    roles=json.loads((SCRIPTS/"institution_review_venues.json").read_bytes())
    terms=json.loads((SCRIPTS/"crossref_field_queries.json").read_bytes())
    if sources_path.exists():
        sources=json.loads(sources_path.read_bytes())
    else:
        sources={}
        issns=list(dict.fromkeys(x[0] for x in roles.values()))
        for i in range(0,len(issns),24):
            data=request("sources",{"filter":"issn:"+"|".join(issns[i:i+24]),"select":"id,display_name,issn,type","per_page":100})
            if data.get("error"):
                raise RuntimeError(f"Source verification failed: {data['error']}")
            for work in data.get("results",[]):
                for issn in work.get("issn") or []:
                    sources[issn]=work
        sources_path.write_text(json.dumps(sources,ensure_ascii=False,indent=2),"utf8")
    if conf_path.exists():
        verified=json.loads(conf_path.read_bytes())
    else:
        queue=[(slug,query) for slug,queries in CONFERENCES.items() for query in queries]
        with ThreadPoolExecutor(3) as pool:
            fetched=list(pool.map(lookup,[query for _,query in queue]))
        verified={}
        for (slug,query),hits in zip(queue,fetched):
            verified.setdefault(slug,[]).extend(hits)
        conf_path.write_text(json.dumps(verified,ensure_ascii=False,indent=2),"utf8")
    specs={}
    for field in FIELDS_V5:
        slug=field["slug"]
        words=terms[slug]
        if slug=="packaging-power-semi":
            words=["advanced semiconductor packaging","chiplet","power semiconductor","power electronic devices"]
        if slug=="nuclear-fusion":
            words=["inertial confinement fusion","magnetic confinement fusion","tokamak","stellarator","fusion plasma","fusion reactor"]
        cfg=dict(name=field["name_zh"],index=field["index"],paradigm="B" if slug in B else "A" if slug in A else "C",
                 work_types=["article","conference-paper"],query=" OR ".join('"'+w+'"' for w in words),search_attribute="title.search")
        entry=sources.get(roles[slug][0])
        candidates=verified.get(slug,[]) if slug in B else ([entry] if entry else [])
        cfg["venues"]={row["id"].rsplit("/",1)[-1]:row["display_name"] for row in candidates}
        specs[slug]=cfg
    if counts_path.exists():
        counts=json.loads(counts_path.read_bytes())
    else:
        counts={}
    def count(slug):
        cfg=specs[slug]
        f=cohort_filter(cfg)
        old=counts.get(slug,{})
        if old.get("filter")==f and old.get("count") is not None:
            return slug,old
        data=request("works",{"filter":f,"select":"id","per_page":1})
        return slug,dict(filter=f,count=data.get("meta",{}).get("count"),error=data.get("error"))
    with ThreadPoolExecutor(3) as pool:
        for slug,row in pool.map(count,specs):
            counts[slug]=row
    counts_path.write_text(json.dumps(counts,ensure_ascii=False,indent=2),"utf8")
    (OUT/"initial_config.json").write_text(json.dumps(specs,ensure_ascii=False,indent=2),"utf8")
    print("Fields",len(counts),"total",sum(x["count"] or 0 for x in counts.values()),"missing",[(k,x["error"]) for k,x in counts.items() if x["count"] is None])
    print("B conference source hits",[(k,len(v)) for k,v in verified.items()])

if __name__=="__main__":
    main()

