"""Build a reproducible field- and era-stratified sample of university-linked research."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from threading import local
from datetime import datetime, timezone
import re
import time

import requests

from history_university_inputs import CUTOFF, OUT, scopes, save, read

API = "https://api.openaire.eu/graph/v4/research-products"
ERAS = [("1950-01-01","1979-12-31"), ("1980-01-01","1999-12-31"), ("2000-01-01","2019-12-31"),
        ("2020-01-01","2025-12-31"), ("2026-01-01", CUTOFF)]
THREAD = local()
# Include historical terms used before today's field labels became common.
EXTRA = {
    "mathematics": ["algebraic topology","functional analysis","differential geometry","probability theory"],
    "ai-ml": ["artificial intelligence","pattern recognition","neural network"],
    "quantum-tech": ["quantum information","quantum cryptography"],
    "semiconductors": ["integrated circuit","transistor design"],
    "aero-engines": ["axial flow compressor","aircraft gas turbine combustion"],
    "telecom-5g": ["mobile radio","cellular radio"],
    "software-systems": ["operating system","database system"],
    "photolithography": ["optical projection lithography","semiconductor lithography"],
    "industrial-software": ["computer aided design","electronic design automation"],
    "industrial-automation": ["numerical control","process control","factory automation","industrial control","flexible manufacturing systems","distributed control system"],
    "high-speed-rail": ["Shinkansen","high speed train"],
    "rf-radar": ["radar systems","microwave circuits","phased array","microwave integrated circuits"],
    "robotics": ["robot manipulator","robot control","mobile robot","robot kinematics"],
    "cnc-machine-tools": ["machine tool","numerical control machine","precision machining","computer numerical control",
                          "CNC machining","machining center","ultraprecision machining","milling chatter"],
    "rare-earths": ["rare earth elements","rare earth metals","rare earth oxides","rare earth minerals",
                    "monazite leaching","bastnaesite flotation","rare earth solvent extraction","lanthanide separation",
                    "monazite processing","neodymium recovery","rare earth recovery"],
    "mechanical-thermal": ["heat transfer","heat exchanger","fluid mechanics","turbulent convection"],
    "civil-megastructures": ["reinforced concrete","prestressed concrete","suspension bridge","structural dynamics","earthquake engineering","cable stayed bridge"],
    "uhv-smart-grid": ["high voltage transmission","electric power system","power system stability","high voltage direct current"],
    "analytical-physical-chem": ["mass spectrometry","analytical spectroscopy","liquid chromatography","chemical kinetics","molecular spectroscopy"],
    "precision-agri": ["variable rate application","crop yield mapping","site specific crop management","agricultural machinery","farm mechanization"],
    "cv-graphics": ["computer vision","image segmentation","computer graphics","object recognition"],
    "cloud-computing": ["distributed computing","distributed system","time sharing system","data center","data centre","cloud storage","cloud infrastructure"],
    "hpc": ["parallel computing","supercomputer","parallel processing","vector processor"],
    "cybersecurity": ["information security","computer security","public key cryptography","network security","intrusion detection","computer network security"],
    "silicon-photonics": ["integrated optics","optical waveguide","photonic integrated circuit"],
    "additive-mfg": ["selective laser melting","stereolithography","rapid prototyping","powder bed fusion"],
    "aeronautics": ["aircraft aerodynamics","aeroelasticity","transonic flow","airfoil"],
    "drones-low-altitude": [
        "unmanned aerial vehicle","unmanned aerial system","aerial robot","aerial robotics","multirotor",
        "UAV","multi-UAV","quadrotor","micro aerial vehicle","autonomous drone","drone swarm",
        "autonomous flight","remotely piloted aircraft",
    ],
    "solar-pv": ["solar cell","photovoltaic conversion","silicon solar cells"],
    "nuclear-fission": ["nuclear reactor","reactor physics","light water reactor"],
    "organic-inorganic-chem": ["organometallic chemistry","asymmetric synthesis","coordination chemistry","organic synthesis"],
    "ceramics-glass": ["structural ceramics","ceramic composites","glass ceramics","oxide glasses"],
    "biopharma-vaccines": ["monoclonal antibodies","vaccine development","therapeutic antibody","recombinant therapeutics"],
    "bioinformatics": ["sequence alignment","computational biology","protein structure prediction"],
    "bci-hci": ["brain computer interface","neural prosthesis","neuroprosthetics"],
    "medtech-imaging": ["magnetic resonance imaging","computed tomography","ultrasound imaging","positron emission tomography"],
    "env-carbon": ["carbon sequestration","wastewater treatment","carbon capture"],
    "crop-science": ["plant breeding","crop improvement","crop genetics"],
    "spaceflight": ["space launch","space shuttle","launch vehicle"],
    "gnss-remote-sensing": ["satellite navigation","satellite geodesy","earth observation"],
    "electronic-materials": ["electronic materials","semiconductor crystal growth","compound semiconductor"],
    "wind-hydro": ["wind power","wind energy","hydroelectric power","hydraulic turbine"],
    "chem-engineering": ["chemical reactor","chemical reaction engineering","distillation column","process intensification",
                         "fluidized bed","petroleum refining","catalytic cracking","hydrodesulfurization"],
    "livestock-aquaculture": [],
}


def jobs():
    for slug, branches in scopes().items():
        for branch, (_, _, query) in enumerate(branches):
            terms = list(dict.fromkeys(re.findall(r'"([^"]+)"',query) + EXTRA.get(slug,[])))
            if not terms:
                raise ValueError(f"No terms for {slug}")
            for term in terms:
                tag = sha256(term.encode()).hexdigest()[:12]
                for era, (start,end) in enumerate(ERAS):
                    for order in (("relevance",) if era == 4 else ("relevance","citations")):
                        path = OUT/"openaire"/slug/f"{branch}_{tag}_{era}_{order}.json"
                        scope = (f"type:publication,instance_type:Article|Conference object,from_publication_date:{start},"
                                 f"to_publication_date:{end},title.search:{term}")
                        yield path, scope, order, term, branch, era


def compact(records):
    works = []
    for w in records:
        orgs = []
        for org in w.get("organizations") or []:
            ids = {k:[v["value"] for v in org.get("pids") or [] if v["scheme"] == k] for k in ("ROR","mag_id")}
            orgs.append([org["id"],org.get("legalName"),ids["ROR"],ids["mag_id"]])
        doi = next((i["value"].lower() for i in w.get("pids") or [] if i["scheme"].lower()=="doi"),None)
        impact = (w.get("indicators") or {}).get("citationImpact") or {}
        works.append([w["id"],doi,w.get("mainTitle"),w["publicationDate"],impact.get("citationCount"),orgs])
    return works


def freeze(job):
    path, scope, order, term, branch, era = job
    if path.exists():
        old = read(path)
        if old["filter"] == scope and old["sort"] == order:
            return
    if not hasattr(THREAD,"session"):
        THREAD.session = requests.Session()
    params = {"filter":scope,"page_size":100,"select":"id,mainTitle,pids,publicationDate,organizations,indicators"}
    if order == "citations":
        params["sort"] = "citation_count:desc"
    for attempt in range(6):
        try:
            resp = THREAD.session.get(API,params=params,timeout=(10,35))
            if resp.status_code == 429:
                time.sleep(min(60,max(4,int(resp.headers.get("Retry-After") or 12))))
                continue
            resp.raise_for_status()
            answer = resp.json()
            break
        except (requests.RequestException,ValueError):
            if attempt == 5:
                raise
            time.sleep(2**attempt)
    else:
        raise RuntimeError("OpenAIRE rate limit")
    works = compact(answer.get("results",[]))
    if len(works) != min(100,answer["header"]["numFound"]):
        raise ValueError(f"Incomplete page {path.name}")
    save(path,{"filter":scope,"sort":order,"term":term,"branch":branch,"era":era,
               "fetched":datetime.now(timezone.utc).isoformat(),"population":answer["header"]["numFound"],"works":works})


def main():
    tasks = list(jobs())
    errors = []
    with ThreadPoolExecutor(10) as pool:
        tickets = {pool.submit(freeze,job):job for job in tasks}
        for i,ticket in enumerate(as_completed(tickets),1):
            try:
                ticket.result()
            except Exception as exc:
                errors.append((str(tickets[ticket][0]),str(exc)[:240]))
            if i % 200 == 0: print(i,"/",len(tasks),"errors",len(errors),flush=True)
    save(OUT/"openaire_errors.json",errors)
    if errors: raise SystemExit(str(errors[:3]))
    print("Complete", len(tasks), flush=True)


if __name__ == "__main__":
    main()
