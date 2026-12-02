"""Calculate recent, authorship-weighted institutional metrics from frozen works."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
import json
import math
import gzip
from hashlib import sha256
from pathlib import Path
from statistics import median, quantiles

ROOT = Path(__file__).resolve().parent.parent
PILOT = ROOT / "output" / "frontier_ranking_pilot"
CONFIG = ROOT / "scripts" / "frontier_ranking_pilots.json"

# Count the named campuses on the byline. Unresolved system-level credit stays
# outside the university table and is never reassigned to a campus by inference.
UNIVERSITY_SYSTEM_IDS = frozenset({
    "I124357947",    # University of London federation
    "I127339247",    # California State University System
    "I173268674",    # Texas A&M University System
    "I23821868",     # American Public University System
    "I2801333002",   # Purdue University System
    "I2803209242",   # University of California System
    "I4210151215",   # Auburn University System
    "I4210159918",   # Ana G. Mendez University System
})

WEIGHTS = {
    "A": {"top10": .50, "frontier": .30, "quality": .20},
    "B": {"top10": .35, "frontier": .40, "quality": .25},
    "C": {"top10": .40, "frontier": .20, "quality": .15, "transfer": .25},
}


def cohort_filter(config):
    types = config.get("work_types", ["article", "conference-paper"])
    if not types or set(types) - {"article", "conference-paper"}:
        raise ValueError(f"Invalid research document types: {types}")
    parts = [
        "publication_year:2021-2025", "is_retracted:false", f"type:{'|'.join(types)}",
        "primary_location.source.type:journal|conference",
    ]
    if config.get("topics"):
        parts.append(f"primary_topic.id:{'|'.join(config['topics'])}")
    if config.get("topic_level"):
        level = config["topic_level"]
        if level not in {"field","subfield"}:
            raise ValueError("Invalid topic hierarchy")
        parts.append(f"primary_topic.{level}.id:{config['topic_value']}")
    if config.get("source_ids"):
        parts.append("primary_location.source.id:" + "|".join(sorted(config["source_ids"])))
    if not config.get("query"):
        if not (config.get("topics") or config.get("topic_level")):
            raise ValueError("Missing topic scope")
        return ",".join(parts)
    attribute = config.get("search_attribute", "title_and_abstract.search")
    if attribute not in {"title.search", "title_and_abstract.search"}:
        raise ValueError(f"Unexpected search field: {attribute}")
    parts.append(f"{attribute}:{config['query']}")
    return ",".join(parts)


def short_id(value):
    return (value or "").rsplit("/", 1)[-1]


@dataclass
class Metrics:
    observed_works: int = 0
    observed_fractional_output: float = 0.0
    output: float = 0.0
    top10: float = 0.0
    frontier: float = 0.0
    industry_collab: float = 0.0
    patent_cited: float = 0.0
    fwci_sum: float = 0.0
    fwci_output: float = 0.0


def annual_top_weights(works):
    citations = defaultdict(Counter)
    for w in works:
        citations[w["publication_year"]][w["cited_by_count"]] += w.get("sampling_weight", 1.0)
    weights = {}
    for year, counts in citations.items():
        remaining = sum(counts.values()) / 10
        for citation_count, tied_works in sorted(counts.items(), reverse=True):
            paid = min(max(remaining, 0), tied_works) if citation_count > 0 else 0
            weights[year, citation_count] = paid / tied_works
            remaining -= paid
    return weights


def identity_map(works, overrides):
    institutions = {}
    for work in works:
        for author in work["authorships"]:
            for inst in author["institutions"]:
                iid = short_id(inst["id"])
                if not iid:
                    continue
                previous = institutions.setdefault(iid, inst)
                for field in ("ror", "type", "country_code"):
                    if previous.get(field) and inst.get(field) and previous[field] != inst[field]:
                        raise ValueError(f"Conflicting {field} for {iid}")
    for source, target in overrides.items():
        if source not in institutions or target not in institutions or institutions[target]["type"] != "education":
            raise ValueError(f"Invalid reviewed affiliation merge: {source} -> {target}")
        if target in overrides:
            raise ValueError(f"Affiliation merge must be direct: {source}")
    by_ror = {}
    canonical = {}
    for iid, inst in sorted(institutions.items()):
        ror = inst.get("ror")
        canonical[iid] = by_ror.setdefault(ror, iid) if ror else iid
        peer = institutions[canonical[iid]]
        if inst.get("type") != peer.get("type") or inst.get("country_code") != peer.get("country_code"):
            raise ValueError(f"Inconsistent shared ROR: {ror}")
    for source, target in overrides.items():
        canonical[source] = canonical[target]
    return institutions, canonical


def author_credit(work, institutions, canonical):
    authors = work["authorships"]
    if work.get("is_authors_truncated") or len(authors) >= 5000:
        raise ValueError(f"Truncated or capped authorship: {work['id']}")
    university = defaultdict(float)
    industry = False
    if not authors:
        return university, industry, 1.0
    unidentified = 0.0
    for author in authors:
        raw_ids = {short_id(inst.get("id")) for inst in author["institutions"] if inst.get("id")}
        ids = {canonical[iid] for iid in raw_ids}
        industry |= any(institutions[iid].get("type") == "company" for iid in raw_ids)
        # If a byline has unparsed affiliation text, reserve that share instead of
        # allocating it to the other identified organizations or authors.
        unknown = sum(not ids_from_raw for ids_from_raw in author["affiliations"])
        slots = len(ids) + unknown
        share = 1 / len(authors) / max(1, slots)
        unidentified += max(unknown, int(not slots)) * share
        for iid in ids:
            if institutions[iid].get("type") == "education" and iid not in UNIVERSITY_SYSTEM_IDS:
                university[iid] += share
    return university, industry, unidentified


def measure(works, config, patent_ids):
    eligible_sources = config["venues"]
    used = Counter()
    yearly = annual_top_weights(works)
    institutions, canonical = identity_map(works, config.get("institution_overrides", {}))
    rows = defaultdict(Metrics)
    unattributed = 0.0
    university_credit = 0.0
    hit_credit = 0.0
    population = sum(w.get("sampling_weight", 1.0) for w in works)
    for work in works:
        mass = work.get("sampling_weight", 1.0)
        if not math.isfinite(mass) or mass < 1:
            raise ValueError("Invalid design weight")
        credit, industry, unknown = author_credit(work, institutions, canonical)
        if sum(credit.values()) + unknown > 1.000000001:
            raise ValueError(f"Authorship mass exceeds one: {work['id']}")
        university_credit += mass * sum(credit.values())
        unattributed += mass * unknown
        year = work["publication_year"]
        top_weight = yearly[year, work["cited_by_count"]]
        hit_credit += mass * top_weight
        source = (work.get("primary_location") or {}).get("source") or {}
        venue_id = short_id(source.get("id"))
        expected_type = "conference" if config["paradigm"] == "B" else "journal"
        frontier = year >= 2023 and venue_id in eligible_sources and source.get("type") == expected_type
        if frontier:
            used[venue_id] += mass
        fwci = work.get("fwci")
        for iid, share in credit.items():
            row = rows[iid]
            row.observed_works += 1
            row.observed_fractional_output += share
            share *= mass
            row.output += share
            row.top10 += share * top_weight
            row.frontier += share if frontier else 0
            row.industry_collab += share * top_weight if industry else 0
            row.patent_cited += share if short_id(work["id"]) in patent_ids else 0
            if fwci is not None and math.isfinite(fwci) and fwci >= 0:
                row.fwci_sum += share * fwci
                row.fwci_output += share
    metadata = {
        "papers_by_year": dict(sorted(Counter(w["publication_year"] for w in works).items())),
        "credited_top10_works": round(hit_credit, 6),
        "population": round(population),
        "unresolved_bylines": sum(bool(w.get("authorships_unresolved")) for w in works),
        "university_share": university_credit / population if population else 0.0,
        "unidentified_share": unattributed / population if population else 0.0,
        "frontier_occurrences": dict(used),
        "universities_with_output": len(rows),
    }
    return rows, institutions, metadata


def p99(values):
    return quantiles(values, n=100, method="inclusive")[98] if len(values) > 1 else values[0]


def assess(works, config, patent_ids=None, recent_frame=None):
    ids = [work["id"] for work in works]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicated work corpus")
    types = config.get("work_types", ["article", "conference-paper"])
    if any(not 2021 <= w["publication_year"] <= 2025 or w["type"] not in types for w in works):
        raise ValueError("Corpus contains works outside the pilot period or research type")
    dois = [w["doi"].lower() for w in works if w.get("doi")]
    if len(dois) != len(set(dois)):
        raise ValueError("Duplicate DOI requires source reconciliation")
    rows, institutions, metadata = measure(works, config, patent_ids or set())
    if recent_frame is not None:
        recent = recent_frame["works"]
        recent_count = recent_frame["population"]
        if len({w["id"] for w in recent}) != len(recent) or abs(sum(w["sampling_weight"] for w in recent) - recent_count) > .0001:
            raise ValueError("Invalid recent-venue frame")
        expected = "conference" if config["paradigm"] == "B" else "journal"
        if any(w["publication_year"] not in (2023,2024,2025)
               or short_id(w["primary_location"]["source"]["id"]) not in config["venues"]
               or w["primary_location"]["source"]["type"] != expected for w in recent):
            raise ValueError("Work outside recent-venue frame")
        identities, canonical = identity_map(works + recent, config.get("institution_overrides", {}))
        venue_mass = Counter()
        credit_by_iid = Counter()
        for w in recent:
            credit,_,_ = author_credit(w,identities,canonical)
            mass = w["sampling_weight"]
            venue_mass[short_id(w["primary_location"]["source"]["id"])] += mass
            for iid,share in credit.items():
                credit_by_iid[iid] += share * mass
        for iid,m in rows.items():
            m.frontier = credit_by_iid[canonical[iid]]
        metadata["frontier_occurrences"] = dict(venue_mass)
        metadata["frontier_frame"] = {"population":recent_count, "observed":len(recent), "filter":recent_frame["filter"],
                                      "seed":recent_frame["seed"]}
    mass_threshold = min(50.0, max(15.0, .005 * metadata["population"]))
    qualifying = {iid:m for iid,m in rows.items() if m.output >= mass_threshold and m.observed_works >= 15}
    quality_metric = "FWCI"
    if any(row.fwci_output / row.output < .8 for row in qualifying.values()):
        quality_metric = "PP(top10)"
    observed = {iid: (m.fwci_sum / m.fwci_output if quality_metric == "FWCI" else m.top10 / m.output)
                for iid,m in qualifying.items()}
    center = median(observed.values()) if observed else None
    weights = WEIGHTS[config["paradigm"]]
    transfer = "patent_cited" if patent_ids is not None else "industry_collab"
    top10_mass = metadata["credited_top10_works"]
    frontier_papers = sum(metadata["frontier_occurrences"].values())
    quality_mass = {iid: (m.fwci_output if quality_metric == "FWCI" else m.output)
                    for iid, m in qualifying.items()}
    raw = [{
        "id": iid, "name": institutions[iid]["display_name"], "ror": institutions[iid]["ror"],
        "country": institutions[iid]["country_code"], "metrics": asdict(m),
        "top10": m.top10, "frontier": m.frontier,
        "top10_corpus_share": m.top10 / top10_mass if top10_mass else None,
        "frontier_corpus_share": m.frontier / frontier_papers if frontier_papers else None,
        "pp_top10": m.top10 / m.output,
        "quality_raw": observed[iid],
        "quality": (quality_mass[iid] * observed[iid] + mass_threshold * center) / (quality_mass[iid] + mass_threshold),
        "transfer": getattr(m, transfer),
    } for iid,m in qualifying.items()]

    ranking = []
    bounds = {}
    if raw:
        for key in weights:
            values = sorted(r[key] for r in raw)
            bounds[key] = {"p99": p99(values), "min": values[0]}
        # Flag a completely unobservable dimension instead of disguising it
        # with redistributed weights or implying a valid composite ranking.
        usable = all(bounds[k]["p99"] > bounds[k]["min"] for k in weights)
        if usable:
            for item in raw:
                scaled = {}
                for key, cap in bounds.items():
                    ceiling, bottom = cap["p99"], cap["min"]
                    x = min(item[key], ceiling)
                    scaled[key] = 100 * ((x-bottom)/(ceiling-bottom) if key=="quality" else (x/ceiling)**.6)
                item["score"] = sum(weights[k]*scaled[k] for k in weights)
                item["normalized"] = scaled
            ranking = sorted(raw, key=lambda row: (-row["score"],row["name"],row["id"]))
    status = "scored" if ranking else ("insufficient_output" if not raw else "degenerate_component")
    sensitivity = {}
    if ranking:
        top = {item["id"] for item in ranking[:8]}
        for component, weight in weights.items():
            # Add five percentage points to one component and scale the others proportionally.
            alternate = {key: (w * (1-weight-.05)/(1-weight) if key != component else w+.05)
                         for key, w in weights.items()}
            ordered = sorted(ranking,
                             key=lambda row: (-sum(alternate[k]*row["normalized"][k] for k in weights),
                                              row["name"], row["id"]))
            sensitivity[component] = len(top & {item["id"] for item in ordered[:8]})
    return {
        "status": status, "sensitivity_top8_plus_5pp": sensitivity,
        "paradigm": config["paradigm"], "weights": weights, "quality_metric": quality_metric,
        "transfer_metric": transfer if config["paradigm"]=="C" else None,
        "observed_paper_count": len(works), "paper_count": metadata["population"], "threshold": mass_threshold, "eligible_count": len(qualifying),
        "quality_prior": center, "normalization_bounds": bounds, "diagnostics": metadata,
        "ranking": ranking,
        "institutions": {iid: dict(metrics=asdict(m), name=institutions[iid]["display_name"],
                                  ror=institutions[iid]["ror"], country=institutions[iid]["country_code"])
                         for iid,m in sorted(rows.items())},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot-dir", type=Path, default=PILOT)
    parser.add_argument("--config", type=Path, default=CONFIG)
    parser.add_argument("--patent-citations", type=Path,
                        help="Optional JSON mapping of domain slugs to independently verified OpenAlex work IDs cited by patents.")
    args = parser.parse_args()
    config = json.loads(args.config.read_bytes())
    patent_links = json.loads(args.patent_citations.read_bytes()) if args.patent_citations else {}
    if set(patent_links) - set(config):
        raise ValueError("Patent-citation data contains unknown fields")
    results = {}
    for slug, specification in config.items():
        source = args.pilot_dir / "snapshots" / (slug+".jsonl")
        manifest_file = source.with_suffix(".json")
        compressed = source.with_suffix(".jsonl.gz")
        if compressed.exists():
            source = compressed
        if not source.exists() or not manifest_file.exists():
            partial = source.with_suffix(".partial")
            partial_rows = len(partial.read_bytes().splitlines()) if partial.exists() else 0
            results[slug] = {"status": "incomplete_snapshot", "downloaded_partial_rows": partial_rows}
            print(slug, "incomplete_snapshot", partial_rows, flush=True)
            continue
        manifest = json.loads(manifest_file.read_bytes())
        frozen = gzip.decompress(source.read_bytes()) if source.suffix == ".gz" else source.read_bytes()
        if "sha256_uncompressed" in manifest and sha256(frozen).hexdigest() != manifest["sha256_uncompressed"]:
            raise ValueError(f"{slug}: snapshot digest mismatch")
        works = [json.loads(line) for line in frozen.splitlines()]
        if len(works) != manifest["rows"] or manifest["filter"] != cohort_filter(specification):
            raise ValueError(f"{slug}: partial snapshot")
        patents = patent_links.get(slug)
        if patents is not None and (isinstance(patents,str) or set(patents) - {short_id(w["id"]) for w in works}):
            raise ValueError(f"{slug}: patent references outside the frozen work corpus")
        venue_path = args.pilot_dir / "recent_venues" / (slug + ".json.gz")
        recent = json.loads(gzip.decompress(venue_path.read_bytes())) if venue_path.exists() else None
        measurement = assess(works, specification, set(patents) if patents is not None else None, recent)
        if measurement["paper_count"] != manifest.get("population", manifest["rows"]):
            raise ValueError(f"{slug}: population weight mismatch")
        measurement["retrieval"] = manifest
        measurement["snapshot_sha256"] = sha256(frozen).hexdigest()
        results[slug] = measurement
        print(slug, measurement["paper_count"], measurement["threshold"], measurement["eligible_count"],
              len(measurement["ranking"]), flush=True)
    target = args.pilot_dir / ("pilot_results.json" if args.pilot_dir.resolve() == PILOT.resolve() else "institution_metrics.json")
    target.write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()

