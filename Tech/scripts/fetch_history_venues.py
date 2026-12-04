"""Cross-check title-independent landmark evidence using journal DOIs and linked organizations."""
from concurrent.futures import ThreadPoolExecutor
from threading import local
import time
import requests

from fetch_university_history import API, ERAS, compact
from history_university_inputs import OUT, ROOT, read, save

THREAD = local()
JOURNALS = ROOT / "scripts/institution_review_venues.json"
# Equal branch representation for the three compound fields. The extra venues are
# Journal of Glaciology, Journal of Animal Science, and IEEE Transactions on Power Electronics.
SUBJECT_VENUES = {
    "mathematics":[(0,"0003-486X"),(0,"0020-9910"),(0,"0001-5962")],
    "packaging-power-semi":[(0,"2156-3950"),(1,"0885-8993")],
    "polar-water":[(0,"0022-1430"),(1,"0043-1397")],
    "livestock-aquaculture":[(0,"0021-8812"),(1,"0044-8486")],
}
# For wider journals, require a match to a field query before inclusion.
REQUIRE_TITLE = {"high-speed-rail","gene-editing","ev-autonomous","electronic-materials",
                 "wind-hydro","env-carbon","spaceflight","silicon-photonics",
                 "aero-engines","hydrogen","medtech-imaging","precision-agri",
                 "cloud-computing","cnc-machine-tools","industrial-automation",
                 "chem-engineering","rf-radar"}


def jobs():
    for slug,(issn,_) in read(JOURNALS).items():
        for branch,source in SUBJECT_VENUES.get(slug,[(0,issn)]):
            for era in range(4):
                yield slug,branch,era,source,OUT/"venues"/slug/f"{branch}_{era}_{source}.json"


def get(url,params):
    if not hasattr(THREAD,"session"):
        THREAD.session = requests.Session()
    for attempt in range(6):
        try:
            r = THREAD.session.get(url,params=params,timeout=(12,40))
            if r.status_code == 429:
                time.sleep(min(60,int(r.headers.get("retry-after") or 8)))
                continue
            r.raise_for_status()
            return r.json()
        except (requests.RequestException,ValueError):
            if attempt == 5: raise
            time.sleep(2**attempt)
    raise RuntimeError("Rate limit")


def fetch(job):
    slug,branch,era,issn,path = job
    if path.exists(): return
    start,end = ERAS[era]
    params = {"filter":f"from-pub-date:{start},until-pub-date:{end},type:journal-article","rows":80,
              "sort":"is-referenced-by-count","order":"desc","select":"DOI,title,published,is-referenced-by-count"}
    url = f"https://api.crossref.org/journals/{issn}/works"
    response = get(url,params)["message"]
    dois = [w["DOI"].lower() for w in response["items"] if w.get("DOI") and w.get("is-referenced-by-count",0)>0]
    papers = {}
    for i in range(0,len(dois),30):
        group = dois[i:i+30]
        data = get(API,{"filter":"ids.doi:"+"|".join(group),"page_size":100,
                        "select":"id,mainTitle,pids,publicationDate,organizations,indicators"})
        for row in compact(data["results"]):
            if row[1] in group and row[1] not in papers:
                papers[row[1]] = row
    save(path,{"issn":issn,"url":url,"query":params,"population":response["total-results"],
               "dois":dois,"works":list(papers.values())})


if __name__ == "__main__":
    errors = []
    def run(job):
        try: fetch(job)
        except Exception as exc: errors.append((job[0],job[2],str(exc)[:200]))
    with ThreadPoolExecutor(4) as pool: list(pool.map(run,jobs()))
    save(OUT/"venue_errors.json",errors)
    if errors: raise SystemExit(str(errors[:4]))
    print("Complete",len(list(jobs())))

