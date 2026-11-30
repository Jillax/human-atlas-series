"""Freeze two specialist journals by publication period for the turbine baseline."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import re
import requests

CACHE = Path(__file__).resolve().parent / "cache_rankings" / "turbine_venues"
VENUES = {"0889-504X":"Journal of Turbomachinery","0742-4795":"Journal of Engineering for Gas Turbines and Power"}


def fetch(task):
    issn,start,end = task
    path = CACHE / f"{issn}_{start}_{end}.json"
    if path.exists():
        return
    params = {"filter":f"from-pub-date:{start}-01-01,until-pub-date:{end}-12-31,type:journal-article,has-affiliation:true",
              "sort":"is-referenced-by-count","rows":500,"select":"DOI,title,container-title,author,published,is-referenced-by-count"}
    response = requests.get(f"https://api.crossref.org/journals/{issn}/works",params=params,timeout=60)
    response.raise_for_status()
    rows = []
    for item in response.json()["message"]["items"]:
        if VENUES[issn].lower() not in str(item["container-title"]).lower():
            raise ValueError(item["container-title"])
        title = " ".join(item.get("title",[]))
        if issn=="0742-4795" and not re.search(r"gas.turbine|aircraft.engine|jet.engine|aero.engine|turbofan|turbojet|turboshaft|combustor|turbine.blade|turbine.vane|axial.compressor",title,re.I):
            continue
        addresses = sorted({a["name"] for author in item.get("author",[]) for a in author.get("affiliation",[]) if a.get("name")})
        rows.append([item["DOI"],title,addresses])
    path.write_text(json.dumps({"url":response.url,"date":response.headers.get("Date"),"records":rows},ensure_ascii=False),"utf8")


if __name__=="__main__":
    CACHE.mkdir(exist_ok=True)
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(fetch,[(j,a,b) for j in VENUES for a,b in [(1986,2004),(2005,2015),(2016,2025)]]))

