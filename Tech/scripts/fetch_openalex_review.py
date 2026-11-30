"""Freeze independent title-query institution counts and missing institution identities."""
import json
import time
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "cache_rankings"
OUT = CACHE / "review_openalex"
TERMS = json.loads((ROOT/"crossref_field_queries.json").read_bytes())


def get(route,params):
    for attempt in range(3):
        r = requests.get("https://api.openalex.org/"+route,params=params,timeout=40)
        if r.status_code != 429 and r.status_code < 500:
            r.raise_for_status()
            return r
        if r.status_code == 429 and "budget" in r.text.lower():
            r.raise_for_status()
        time.sleep(5*(attempt+1))
    r.raise_for_status()


def main():
    OUT.mkdir(exist_ok=True)
    for slug,terms in TERMS.items():
        path = OUT/(slug+".json")
        phrases = [t for t in terms if not (slug=="packaging-power-semi" and t=="advanced packaging")]
        if slug=="packaging-power-semi":
            phrases += ["advanced semiconductor packaging","advanced electronic packaging"]
        if slug=="rare-earths":
            phrases += ["rare earth extraction","rare earth recovery","rare earth processing"]
        if path.exists():
            continue
        f = "publication_year:2016-2025,is_retracted:false,type:article,title.search:"+" OR ".join('"'+t+'"' for t in phrases)
        r=get("works",{"filter":f,"group_by":"authorships.institutions.id","per_page":100})
        d=r.json()
        path.write_text(json.dumps(dict(query=r.url,terms=phrases,count=d["meta"]["count"],
            interpretation=d["meta"].get("x_query",{}).get("oql"),groups=d["group_by"]),ensure_ascii=False),"utf8")
        time.sleep(.25)
    # Retain the full response, including out-of-dictionary institutions for auditing.
    meta_path=CACHE/"review_extra_institutions.json"
    known=json.loads((CACHE/"openalex_inst_meta.json").read_bytes())
    extra=json.loads(meta_path.read_bytes()) if meta_path.exists() else {}
    ids=sorted({g["key"].split("/")[-1] for p in OUT.glob("*.json") for g in json.loads(p.read_bytes())["groups"]}-known.keys()-extra.keys())
    for start in range(0,len(ids),80):
        r=get("institutions",{"filter":"ids.openalex:"+"|".join(ids[start:start+80]),"select":"id,display_name,country_code,type","per_page":100})
        for item in r.json()["results"]:
            extra[item["id"].split("/")[-1]]=item
        meta_path.write_text(json.dumps(extra,ensure_ascii=False),"utf8")
        time.sleep(.25)


if __name__=="__main__":
    main()

