"""Field-specific DOI samples. All scoring uses local, frozen inputs."""
from collections import defaultdict
from functools import lru_cache
from html import unescape
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
QUERIES = json.loads((ROOT / "crossref_field_queries.json").read_bytes())
CACHE = ROOT / "cache_rankings" / "crossref_topics"


@lru_cache(maxsize=100000)
def normalize(text):
    folded = unicodedata.normalize("NFKD", unescape(text)).encode("ascii", "ignore").decode().lower()
    return " ".join(re.findall(r"[a-z0-9]+", folded))


def institution_matcher(meta):
    by_first = defaultdict(list)
    aliases = defaultdict(set)
    for iid, item in meta.items():
        name = normalize(item["display_name"]).removeprefix("the ")
        if len(name) >= 8 and len(name.split()) >= 2:
            aliases[name].add(iid)
    common_variants = {
        "University of Illinois Urbana-Champaign": ["University of Illinois at Urbana Champaign"],
        "École Polytechnique Fédérale de Lausanne": ["EPFL"],
        "Massachusetts Institute of Technology": ["Massachusetts Inst of Technology"],
        "University of California San Diego": ["University of California at San Diego"],
        "National Yang Ming Chiao Tung University": ["National Yang Ming Chiao Tung University"],
    }
    for iid, item in meta.items():
        for alias in common_variants.get(item["display_name"], []):
            aliases[normalize(alias)].add(iid)
    # Generic institute names are shared internationally. Require local context.
    contexts = {
        "institute of chemistry": ("beijing", "chinese academy of sciences"),
        "institute of microelectronics": ("singapore",),
        "institute of metal research": ("shenyang", "chinese academy of sciences"),
        "institute of environmental engineering": ("zurich", "switzerland", "eth"),
        "institute for advanced study": ("princeton",),
        "southeast university": ("nanjing","china","jiangsu"),
        "national research council": ("italy","italia","italian","roma","rome","pisa"),
        "institute of plasma physics": ("hefei","chinese academy of sciences"),
        "institute for theoretical physics": ("zurich","switzerland","bern"),
        "integrated systems laboratory": ("zurich","switzerland","eth"),
        "national cancer institute": ("bethesda","frederick","maryland","national institutes of health"),
        "northwestern university": ("illinois","evanston","chicago","usa","united states"),
        "national physical laboratory": ("teddington","middlesex","united kingdom","england"),
        "national institute of metrology": ("beijing","china"),
    }
    for name, ids in aliases.items():
        if len(ids) == 1:
            by_first[name.split()[0]].append((" " + name + " ", next(iter(ids))))
    @lru_cache(maxsize=100000)
    def match(text):
        addr = " " + normalize(text) + " "
        matches = [(alias, iid) for word in set(addr.split()) for alias, iid in by_first.get(word, ()) if alias in addr]
        if " northeastern university " in addr:
            if " shenyang " in addr or " liaoning " in addr:
                matches.append((" northeastern university ","I9224756"))
            elif " boston " in addr or " massachusetts " in addr:
                matches.append((" northeastern university ","I12912129"))
        return {iid for alias, iid in matches
                if not any(alias != other and alias in other for other, _ in matches)
                and (alias.strip() not in contexts or any(c in addr for c in contexts[alias.strip()]))}
    return match


def title_matches(title, query, slug):
    words = normalize(title).split()
    if not words or words[0] in {"retraction", "erratum", "corrigendum", "correction", "editorial"}:
        return False
    def forms(word):
        if word.endswith("ies"):
            return {word, word[:-3]+"y"}
        return {word, word[:-1]} if word.endswith("s") and not word.endswith(("ss","ics","sis","gas")) else {word}
    tokens = set().union(*(forms(w) for w in words))
    if not all(forms(w) & tokens for w in normalize(query).split()):
        return False
    if slug == "packaging-power-semi" and query == "advanced packaging":
        return any(w.startswith(("semiconductor","chip","electronic","interconnect","wafer","microelectronic","circuit")) for w in words)
    return True


def is_rare_earth_processing(title):
    words = set(normalize(title).split())
    processes = {"extraction", "separation", "leaching", "flotation", "recovery", "recycling",
                 "metallurgy", "hydrometallurgy", "processing", "beneficiation"}
    return "rare" in words and bool({"earth","earths"} & words) and bool(processes & words)


def publication_sample(slug, match):
    docs = {}
    for i, query in enumerate(QUERIES[slug]):
        snapshot = json.loads((CACHE / f"{slug}_{i}.json").read_bytes())
        if parse_qs(urlparse(snapshot["request"]).query).get("query.title") != [query]:
            raise ValueError(f"Refresh snapshot with fetch_institution_samples.py: {slug}, {query}")
        for doi,title,year,cites,affs in snapshot["records"]:
            if not title_matches(title, query, slug):
                continue
            docs[doi] = (year,cites,affs)
    by_period = defaultdict(list)
    for year,cites,_ in docs.values():
        by_period[(year-2016)//2].append(cites)
    # Percentile mid-rank includes ties; each DOI counts only once per institution.
    volume = defaultdict(float)
    impact = defaultdict(float)
    observed = defaultdict(int)
    matched = 0
    for year,cites,affs in docs.values():
        ids = set().union(*(match(aff) for aff in affs))
        if not ids:
            continue
        matched += 1
        cohort = by_period[(year-2016)//2]
        percentile = sum((value < cites) + 0.5*(value == cites) for value in cohort)/len(cohort)
        for iid in ids:
            volume[iid] += 1/len(ids)
            impact[iid] += percentile/len(ids)
            observed[iid] += 1
    # Use average citation percentile with shrinkage to the cohort median,
    # so one highly cited paper cannot determine an institution's impact.
    quality = {iid:(impact[iid]+2.5)/(v+5) for iid,v in volume.items()}
    return volume,quality,observed,matched,len(docs)


def composite(base, sample, meta, matchable, base_weight):
    volume, quality, observed, matched, total = sample
    name_ids = {(m["display_name"], m.get("country_code")):i for i,m in meta.items()}
    rows = {}
    for key,(name,cc,value) in base.items():
        rows[key if key in meta else name_ids.get((name,cc),key)] = (name,cc,float(value))
    for key, n in observed.items():
        if n >= 2 and key not in rows and matchable(key):
            m = meta[key]
            rows[key] = (m["display_name"],m["country_code"],0.)
    peak = max(v for _,_,v in rows.values()) or 1
    max_volume = max((volume.get(k,0) for k in rows),default=1) or 1
    output = {}
    details = {}
    for key,(name,cc,base_value) in rows.items():
        production = volume.get(key,0)/max_volume
        citation = quality.get(key,0)
        def score(weight):
            return round(100*(weight*base_value/peak+(1-weight)*(.65*production+.35*citation)),6)
        output[key] = (name,cc,score(base_weight))
        details[key] = dict(base=round(base_value/peak,6), matched_dois=observed.get(key,0),
                            output=round(production,6), impact=round(citation,6),
                            alternate=score(max(0,base_weight-.1)) if base_weight else round(100*(.55*production+.45*citation),6))
    return output,details


def turbine_baseline(meta, match, eligible):
    """Equal-weight the two venues and three periods; split credit per DOI."""
    from fetch_turbine_venues import CACHE as venues, VENUES
    score = defaultdict(float)
    stats = []
    by_name = {m["display_name"]:iid for iid,m in meta.items()}
    for issn in VENUES:
        for start,end in [(1986,2004),(2005,2015),(2016,2025)]:
            path = venues / f"{issn}_{start}_{end}.json"
            records = json.loads(path.read_bytes())["records"]
            counts = defaultdict(float)
            matched = 0
            for doi,title,addresses in records:
                ids = set().union(*(match(a) for a in addresses))
                for a in addresses:
                    lower = a.lower()
                    if "whittle lab" in lower:
                        ids.add(by_name["University of Cambridge"])
                    if "nasa lewis research center" in lower:
                        ids.add(by_name["Glenn Research Center"])
                ids = {iid for iid in ids if eligible(iid)}
                if not ids:
                    continue
                matched += 1
                for iid in ids:
                    counts[iid] += 1/len(ids)
            if not matched:
                raise ValueError(f"Empty specialist journal stratum: {path}")
            stats.append(f"{issn} {start}–{end}: {matched}/{len(records)}")
            for iid,n in counts.items():
                score[iid] += n / matched / 6
    entries = {iid:(meta[iid]["display_name"],meta[iid]["country_code"],v) for iid,v in score.items()}
    return entries, "两本 ASME 专刊 1986–2025 高被引样本，各刊与三个时段等权，合作机构分摊；" + "；".join(stats)
