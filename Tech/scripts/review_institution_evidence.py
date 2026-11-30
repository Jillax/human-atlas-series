"""Cross-check seats with distinct DOI records from a second retrieval and a specialty journal."""
from collections import defaultdict
import json
from pathlib import Path
from institution_composite import QUERIES, CACHE, title_matches

# These journals focus on the whole domain or a named part of it. A broad or
# adjacent journal only contributes when the title also matches the field.
DIRECT = set("""mathematics particle-nuclear condensed-matter astronomy quantum-tech optics-photonics
metrology-horology applied-math ai-ml software-systems cloud-computing industrial-software
telecom-5g cybersecurity semiconductors packaging-power-semi displays sensors-mems
rf-radar additive-mfg aero-engines civil-megastructures mining-geo oil-gas oceanography
uhv-smart-grid nuclear-fission nuclear-fusion hydrogen organic-inorganic-chem
analytical-physical-chem polymers metallurgy ceramics-glass nanotech rare-earths
chem-engineering gene-editing biopharma-vaccines bioinformatics oncology immunology-id
neuroscience bci-hci medtech-imaging climate-meteorology geology-seismology polar-water
crop-science precision-agri livestock-aquaculture food-science cnc-machine-tools""".split())


# A venue can provide a narrow replacement for a demonstrably over-broad
# baseline. Separate those papers from verification by a stable DOI split.
DEDICATED_BASELINES = {"cloud-computing", "telecom-5g", "semiconductors", "rf-radar"}
def dedicated_training(slug, doi):
    import hashlib
    return slug in DEDICATED_BASELINES and hashlib.sha256(doi.lower().encode()).digest()[0] % 2 == 0


def dedicated_baseline(slug, meta, match, eligible):
    venue = json.loads((CACHE.parent/"review_venues"/f"{slug}.json").read_bytes())
    counts = defaultdict(float)
    matched = 0
    topic_dois = {r[0].lower() for i in range(len(QUERIES[slug])) for r in
                  json.loads((CACHE/f"{slug}_{i}.json").read_bytes())["records"]}
    for doi,title,year,addresses in venue["records"]:
        if not dedicated_training(slug,doi) or doi.lower() in topic_dois:
            continue
        ids = {iid for address in addresses for iid in match(address) if eligible(iid)}
        if ids:
            matched += 1
            for iid in ids:
                counts[iid] += 1/len(ids)
    if matched < 25:
        raise ValueError(f"{slug}: insufficient specialist baseline")
    return ({iid:(meta[iid]["display_name"],meta[iid]["country_code"],n) for iid,n in counts.items()},
            f"{venue['journal']} 1995–2025 高引用署名样本；按 DOI 固定分半，排除专题重复 DOI，计分组可识别 {matched} 篇")

def review(slug, match):
    terms = QUERIES[slug]
    excluded = set()
    # Exclude every DOI returned in the scoring queries, even discarded ones.
    for i in range(len(terms)):
        items = json.loads((CACHE/f"{slug}_{i}.json").read_bytes())["records"]
        excluded.update(r[0].lower() for r in items)
    if slug == "aero-engines":
        for p in (CACHE.parent/"turbine_venues").glob("*.json"):
            excluded.update(r[0].lower() for r in json.loads(p.read_bytes())["records"])
    if slug in DEDICATED_BASELINES:
        venue_rows = json.loads((CACHE.parent/"review_venues"/f"{slug}.json").read_bytes())["records"]
        excluded.update(doi.lower() for doi, *_ in venue_rows if dedicated_training(slug, doi))
    docs = {}
    for i, query in enumerate(terms):
        for folder in ("review_topics", "review_continuation"):
            snap = json.loads((CACHE.parent/folder/f"{slug}_{i}.json").read_bytes())
            for doi,title,year,cites,addresses in snap["records"]:
                if doi.lower() not in excluded and title_matches(title,query,slug):
                    docs[doi.lower()] = (title,addresses,"专题复核",year)
    venue = json.loads((CACHE.parent/"review_venues"/f"{slug}.json").read_bytes())
    if venue["records"] and venue["expected"].lower() not in venue["journal"].lower():
        raise ValueError(f"Unexpected journal for {slug}: {venue['journal']}")
    for doi,title,year,addresses in venue["records"]:
        if doi.lower() in excluded or title.lower().startswith(("erratum","corrigendum","correction","editorial","retraction")):
            continue
        if slug in DIRECT or any(title_matches(title,q,slug) for q in terms):
            docs.setdefault(doi.lower(),(title,addresses,"专业期刊",year))
    for file in sorted((CACHE.parent / "seat_checks" / slug).glob("*.json")):
        snap = json.loads(file.read_bytes())
        for doi,title,year,addresses in snap["records"]:
            if doi.lower() not in excluded and title_matches(title,snap["term"],slug):
                docs.setdefault(doi.lower(),(title,addresses,"机构定向复核",year))
    support = defaultdict(dict)
    for doi,(title,addresses,origin,year) in docs.items():
        for address in addresses:
            for iid in match(address):
                support[iid][doi] = dict(doi=doi,title=title,affiliation=address,source=origin,year=year)
    return support, len(docs), venue["expected"]

