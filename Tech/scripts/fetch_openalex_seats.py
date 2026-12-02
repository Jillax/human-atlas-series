"""Collect DOI records for leading institutions that need corroboration."""
from collections import defaultdict
from hashlib import sha256
import json
import time
from fetch_openalex_review import get, CACHE
from apply_quant_institutions import FIELDS_V5, institution_matcher, load_csrankings, rank_field
from institution_composite import QUERIES

def read(path):
    return json.loads(path.read_bytes())

def main():
    meta = read(CACHE/"openalex_inst_meta.json")
    recent = read(CACHE/"openalex_recent_2016_2025.json")
    match = institution_matcher(meta)
    csr = load_csrankings()
    names = defaultdict(set)
    for iid, inst in meta.items():
        names[inst["display_name"]].add(iid)
    for field in FIELDS_V5:
        slug = field["slug"]
        try:
            rank_field(field,recent,meta,csr,match)
            continue
        except ValueError as exc:
            if "Insufficient ranked institutions" not in str(exc):
                continue
        tasks = []
        rank_field(field,recent,meta,csr,match,audit_tasks=tasks)
        ids = sorted(set().union(*(names[name] for _,name,_ in tasks)))
        queries = list(QUERIES[slug])
        if slug == "packaging-power-semi":
            queries.remove("advanced packaging")
        title = " OR ".join('"' + term + '"' for term in queries)
        if slug == "rare-earths":
            title = '"rare earth" AND (extraction OR separation OR leaching OR flotation OR recovery OR recycling OR metallurgy OR hydrometallurgy OR processing)' 
        directory = CACHE/"review_openalex_works"/slug
        directory.mkdir(exist_ok=True,parents=True)
        for offset in range(0,len(ids),3):
            targets = ids[offset:offset+3]
            key = sha256(("|".join(targets)+title).encode()).hexdigest()[:18]
            output = directory/(key+".json")
            if output.exists():
                continue
            params = {"filter":"publication_year:1995-2025,is_retracted:false,type:article,has_doi:true,"
                       "authorships.institutions.id:"+"|".join(targets)+",title.search:"+title,
                      "per_page":100,"select":"doi,title,publication_year,authorships"}
            r = get("works",params)
            works = r.json()["results"]
            output.write_text(json.dumps(dict(url=r.url, institutions=targets,works=works),ensure_ascii=False),"utf8")
            print(slug,len(works),flush=True)
            time.sleep(.2)

if __name__ == "__main__":
    main()
