"""Cross-check seats with distinct DOI records from a second retrieval and a specialty journal."""
from collections import defaultdict
import json
from pathlib import Path
from institution_composite import QUERIES, CACHE, title_matches, is_rare_earth_processing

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


FOCUSED_BASELINES = {"cloud-computing", "telecom-5g", "semiconductors", "rf-radar", "rare-earths"}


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
    if slug in FOCUSED_BASELINES - {"rare-earths"}:
        # Older builds used half this journal as a baseline. Leave those
        # records out of the comparison to keep the review set longitudinally comparable.
        from hashlib import sha256
        venue_rows = json.loads((CACHE.parent/"review_venues"/f"{slug}.json").read_bytes())["records"]
        excluded.update(doi.lower() for doi, *_ in venue_rows if sha256(doi.lower().encode()).digest()[0] % 2 == 0)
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
    indexed_dois = set()
    for file in sorted((CACHE.parent / "review_openalex_works" / slug).glob("*.json")):
        snap = json.loads(file.read_bytes())
        for work in snap["works"]:
            doi = work["doi"].removeprefix("https://doi.org/").lower()
            title = work["title"]
            on_topic = any(title_matches(title,query,slug) for query in terms)
            if slug == "rare-earths":
                on_topic = on_topic or is_rare_earth_processing(title)
            if doi in excluded or not on_topic:
                continue
            for author in work["authorships"]:
                affiliation = "; ".join(author.get("raw_affiliation_strings", []))
                for inst in author["institutions"]:
                    iid = inst["id"].split("/")[-1]
                    if iid not in snap["institutions"]:
                        continue
                    support[iid].setdefault(doi, dict(doi=doi,title=title,affiliation=affiliation,
                        source="OpenAlex 机构标识",year=work["publication_year"],institution_id=iid))
                    indexed_dois.add(doi)
    return support, len(docs.keys() | indexed_dois), venue["expected"]

