"""Build reproducible, evidence-linked university rankings for all 72 TECH fields."""
import argparse
import csv
from dataclasses import asdict
import gzip
import json
import re
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations

from fetch_frontier_all import OUT, ROOT, write_json
from frontier_ranking import WEIGHTS, annual_top_weights, author_credit, identity_map, measure, short_id
from refine_quant_institutions import CC_ZH
from report_frontier_all import labels

RANK_FILE = ROOT / "scripts" / "cache_rankings" / "frontier_top8_all72.json"
FRAME_DIRS = {"keyword": OUT, "topic": OUT / "topic_broad", "venues": OUT / "topic_core"}
FRAME_NAMES = {"keyword": "题名与专题检索", "topic": "不限会刊主题检索", "venues": "主题与指定会刊交集"}
MAIN_MIX = {"keyword": .65, "topic": .35}
VENUE_MIX = {"keyword": .35, "venues": .65}
# Verifiable university units are credited to their parent during author counting.
# Multi-owner centers and stand-alone public research institutes keep their share.
REVIEWED_PARENT = {
    "I4405261073": ("I205783295", "Cornell University", "05bnh6r87", "US"),
    "I4405259781": ("I186903577", "University of Luxembourg", "036x5ad56", "LU"),
    "I4405254040": ("I66946132", "University of Maryland, College Park", "047s2c258", "US"),
}
RESEARCH_ONLY = {"I4210124175", "I49595703", "I4210137199"}
NORTHEASTERN_CHINA = "I9224756"
NAMES_ZH = json.loads((ROOT / "scripts" / "frontier_names_zh.json").read_bytes())
DISPLAY_ABBREVIATIONS = {
    "I75027704": "UT Knoxville",
    "I137902535": "NC State",
    "I581031": "ICAR-CIFE",
    "I1297991670": "SWUST",
    "I24057909": "BAU",
    "I126744593": "UMB",
    "I134900695": "TNAU",
    "I145286018": "SRMIST",
    "I154127411": "PUT",
    "I193033237": "ISAE-SUPAERO",
    "I21370196": "AUTH",
    "I3045169105": "SUSTech",
    "I4104125": "UFSC",
    "I4210096899": "JUST",
    "I4210165038": "UCAS",
    "I43922553": "WUST",
    "I4405261251": "HKUST(GZ)",
    "I4510145": "JXUST",
    "I51622183": "SUST",
    "I61057504": "FAFU",
    "I79272384": "UMBC",
    "I876193797": "VIT",
    "I98210582": "RGIPT",
    "I98704320": "Icahn Mount Sinai",
}



REVIEW_TITLE = re.compile(
    r"^review of particle physics\b|^review of\s+|"
    r"^(?:a|an) (?:(?:comprehensive|systematic|scoping|critical|narrative|brief|updated|literature) )+review\b|"
    r"[:–—-]\s*(?:a |an )?(?:(?:comprehensive|systematic|scoping|critical|narrative|updated|literature) )*"
    r"(?:review|meta-analysis|systematic review and meta-analysis)\s*[.!]?$",
    re.IGNORECASE,
)


NOTICE_TITLE = re.compile(
    r"^(?:(?:publisher|author) correction|correction to|erratum|corrigendum|"
    r"retraction (?:notice|note)|expression of concern)(?:\s*[:：–—-]|\s+to\b|$)"
    r"|^correction to\s*[:：]|^retracted\s*[:：]", re.IGNORECASE,
)
TRANSLATED_RECORD = re.compile(r"[【［\[]JST[^】］\]]{0,25}(?:機械翻訳|机械翻译)[】］\]]", re.IGNORECASE)


def exclusion_reason(work):
    title = " ".join((work.get("title") or "").split())
    if NOTICE_TITLE.search(title):
        return "notice"
    if not work.get("doi") and TRANSLATED_RECORD.search(title):
        return "translation_unresolved"
    if REVIEW_TITLE.search(title):
        return "review"
    return None


def original_by_title(work):
    return exclusion_reason(work) is None


def reconcile_byline(work):
    for author in work["authorships"]:
        for position, affiliation in enumerate(author["institutions"]):
            iid = short_id(affiliation["id"])
            if iid in REVIEWED_PARENT:
                parent, name, ror, cc = REVIEWED_PARENT[iid]
                author["institutions"][position] = {"id": parent, "display_name": name,
                    "ror": f"https://ror.org/{ror}", "country_code": cc, "type": "education"}
            if iid in RESEARCH_ONLY:
                author["institutions"][position] = {**affiliation, "type": "facility"}
    return work


def read(path):
    return json.loads(path.read_bytes())


def institution_key(row, iid):
    return row.get("ror") or iid


def record_proof(details, key, work):
    entry = (work["cited_by_count"], short_id(work["id"]), work["publication_year"],
             work["title"], work.get("doi"))
    by_id = {item[1]: item for item in details[key]}
    if entry[1] not in by_id or entry[0] > by_id[entry[1]][0]:
        by_id[entry[1]] = entry
    details[key] = sorted(by_id.values(), key=lambda item: (-item[0], item[1]))[:3]


def load_frame(directory, slug, snapshot, excluded):
    manifest = snapshot["retrieval"]
    raw = gzip.decompress((directory / "snapshots" / f"{slug}.jsonl.gz").read_bytes())
    if sha256(raw).hexdigest() != snapshot["snapshot_sha256"]:
        raise ValueError(f"{slug}: changed snapshot in {directory.name}")
    works = [json.loads(line) for line in raw.splitlines()]
    if len(works) != manifest["rows"]:
        raise ValueError(f"{slug}: snapshot size changed")
    def select(works):
        rows = []
        for work in works:
            reason = exclusion_reason(work)
            if reason:
                excluded[reason].add(short_id(work["id"]))
            else:
                rows.append(reconcile_byline(work))
        return rows

    rows = select(works)
    venue_path = directory / "recent_venues" / f"{slug}.json.gz"
    venues = None
    if venue_path.exists():
        venues = select(json.loads(gzip.decompress(venue_path.read_bytes()))["works"])
    for batch in (rows, venues or []):
        if len({w["id"] for w in batch}) != len(batch) or any(
                not 2021 <= w["publication_year"] <= 2025 or w["type"] not in ("article", "conference-paper")
                for w in batch):
            raise ValueError(f"{slug}: invalid year, type or duplicate paper")
    return rows, venues


def load_observations(batch, slug, config, names=None, proofs=None, details=None, frame_ids=None, omitted=None):
    rows, venue_rows = batch
    if omitted is not None:
        rows = [w for w in rows if w["publication_year"] != omitted]
        if venue_rows is not None:
            venue_rows = [w for w in venue_rows if w["publication_year"] != omitted]
    institutions, canonical = identity_map(rows, {})
    recent_output = Counter()
    signal_counts = defaultdict(Counter)
    cutoff = annual_top_weights(rows)
    expected_source = "conference" if config["paradigm"] == "B" else "journal"
    company_output = Counter()
    for work in rows:
        credit, industry, _ = author_credit(work, institutions, canonical)
        mass = work.get("sampling_weight", 1)
        for iid, share in credit.items():
            record = institutions[iid]
            key = institution_key(record, iid)
            if names is not None:
                names.setdefault(key, (iid, record))
            paper = short_id(work["id"])
            by_year = work["publication_year"]
            if proofs is not None:
                proofs[key][paper] = by_year
                frame_ids[key].add(paper)
                record_proof(details, key, work)
            signals = signal_counts[key]
            top = cutoff[by_year, work["cited_by_count"]] > 0
            signals["top10"] += int(top)
            if by_year >= 2023:
                signals["recent_output"] += 1
                source = (work.get("primary_location") or {}).get("source") or {}
                if venue_rows is None and source.get("type") == expected_source and short_id(source.get("id")) in config["venues"]:
                    signals["frontier"] += 1
                recent_output[key] += share * mass
            if industry:
                signals["industry_collab"] += int(top)
                signals["company_output"] += 1
                company_output[key] += share * mass
    any_venue_sampled = any(w["sampling_weight"] > 1 for w in venue_rows or ())
    venue_extra = Counter()
    if venue_rows is not None:
        metadata, alias = identity_map(venue_rows, {})
        for work in venue_rows:
            credit, _, _ = author_credit(work, metadata, alias)
            for iid, share in credit.items():
                key = institution_key(metadata[iid], iid)
                if proofs is not None:
                    names.setdefault(key, (iid, metadata[iid]))
                    paper = short_id(work["id"])
                    proofs[key][paper] = work["publication_year"]
                    frame_ids[key].add(paper)
                    record_proof(details, key, work)
                signal_counts[key]["frontier"] += 1
                venue_extra[key] += share * work["sampling_weight"]
    values = {}
    measurements, _, _ = measure(rows, config, set())
    for iid, metrics in measurements.items():
        key = institution_key(institutions[iid], iid)
        if key in values:
            raise ValueError(f"{slug}: duplicate institution identity in frame")
        values[key] = {**asdict(metrics), "recent_output": recent_output[key], "company_output": company_output[key]}
        if venue_rows is not None:
            values[key]["frontier"] = venue_extra[key]
    for key, credit in venue_extra.items():
        values.setdefault(key, {"output":0, "top10":0, "observed_works":0, "observed_fractional_output":0,
                                "industry_collab":0, "recent_output":0, "company_output":0})["frontier"] = credit
    for key, row in values.items():
        row["signal_counts"] = signal_counts[key]
        if venue_rows is not None:
            row["venue_sampled"] = any_venue_sampled
    return values


def measure_range(values, metric, sampled, shrink=5):
    if metric == "quality":
        total = sum(row["output"] for row in values.values())
        center = sum(row["top10"] for row in values.values()) / total if total else 0
        quality = {}
        for key, row in values.items():
            if not row["output"]:
                continue
            support = row["observed_fractional_output"]
            share = row["top10"] / row["output"]
            quality[key] = (support * share + shrink * center) / (support + shrink)
        return quality
    estimates = {}
    for key, row in values.items():
        evidence = row["observed_works"] if metric == "output" else row["signal_counts"][metric]
        value = row.get(metric, 0)
        if metric == "frontier" and "venue_sampled" in row:
            is_sample = row["venue_sampled"]
        else:
            is_sample = sampled
        estimates[key] = value * evidence / (evidence + 3) if is_sample else value
    return estimates


def normalize(values):
    maximum = max(values.values(), default=0)
    if maximum <= 0:
        return {}
    return {key: 100 * (value / maximum) ** .6 for key, value in values.items() if value > 0}


def component(frames, sampled, metric, mixture, shrink=5):
    measured = {name: normalize(measure_range(frames[name], metric, sampled[name], shrink))
                for name in mixture if name in frames}
    active = {name: mixture[name] for name, values in measured.items() if values}
    total = sum(active.values())
    combined = Counter()
    for name, weight in active.items():
        for key, value in measured[name].items():
            combined[key] += weight / total * value
    return dict(combined), {name: weight / total for name, weight in active.items()}


def population_evidence(slug, scope):
    """Keep verified lower bounds separate. Overlapping frames are never added."""
    counts = Counter()
    sources = {}
    for path, suffix in [(OUT / "topic_core" / "global_checks", ",citation_normalized_percentile.is_in_top_10_percent:true"),
                         (OUT / "eligibility_counts", "")]:
        file = path / (slug + ".json")
        if not file.exists():
            continue
        frame = read(file)
        if frame["filter"] != scope + suffix:
            continue
        sources[path.name] = frame["filter"]
        for row in frame["groups"]:
            iid = short_id(row["key"])
            counts[iid] = max(counts[iid], row["count"])
    return counts, sources


def evaluate(slug, config, datasets):
    names, proofs, details = {}, defaultdict(dict), defaultdict(list)
    frames, sampled, batches, frame_ids = {}, {}, {}, {}
    excluded = defaultdict(set)
    for name, dataset in datasets.items():
        snapshot = dataset.get(slug, {})
        if "retrieval" in snapshot:
            batches[name] = load_frame(FRAME_DIRS[name], slug, snapshot, excluded)
            frame_ids[name] = defaultdict(set)
            frames[name] = load_observations(batches[name], slug, config, names, proofs, details, frame_ids[name])
            sampled[name] = snapshot["retrieval"]["design"] != "census"
    counts, count_sources = population_evidence(slug, datasets["topic"][slug]["retrieval"]["filter"])
    eligible = {key for key, records in proofs.items()
                if len(records) >= 8 and len(set(records.values())) >= 3
                and max(len(records), counts[names[key][0]]) >= 20}
    if len(eligible) < 8:
        raise ValueError(f"{slug}: only {len(eligible)} institutions meet the volume and byline thresholds")
    mixture = {"keyword": .35, "topic": .65} if slug == "mathematics" else MAIN_MIX
    orig = WEIGHTS[config["paradigm"]]

    def score_frames(frames, mixture):
        outputs, output_mix = component(frames, sampled, "output", mixture)
        cited, cited_mix = component(frames, sampled, "top10", mixture)
        frontier, venue_mix = component(frames, sampled, "frontier", VENUE_MIX)
        if not frontier:
            frontier, venue_mix = component(frames, sampled, "recent_output", mixture)
            venue_method = "近三年分数发文"
        else:
            venue_method = "近三年指定会刊"
        qualities, quality_mix = component(frames, sampled, "quality", mixture)
        transfer, transfer_mix = component(frames, sampled, "industry_collab", mixture)
        if not transfer:
            transfer, transfer_mix = component(frames, sampled, "company_output", mixture)
            transfer_method = "校企合著"
        else:
            transfer_method = "高被引校企合著"
        components = {
            "top10": {k: .8 * cited.get(k, 0) + .2 * outputs.get(k, 0) for k in cited.keys() | outputs.keys()}
                     if cited else outputs,
            "frontier": frontier,
            "quality": qualities,
            "transfer": transfer,
        }
        active = {k: w for k, w in orig.items() if components[k]}
        weights = {k: w / sum(active.values()) for k, w in active.items()}
        if len(weights) < 2:
            raise ValueError(f"{slug}: insufficient independent metrics")
        return components, weights, output_mix, cited_mix, venue_mix, quality_mix, transfer_mix, venue_method, transfer_method
    components, weights, output_mix, cited_mix, venue_mix, quality_mix, transfer_mix, venue_method, transfer_method = score_frames(frames, mixture)
    rows = []
    for key in names:
        iid, info = names[key]
        corroborated = len(proofs[key])
        years = sorted(set(proofs[key].values()))
        scores = {part: components[part].get(key, 0) for part in weights}
        value = sum(weights[part] * x for part, x in scores.items())
        name = info["display_name"]
        name_en, name_zh = labels(name)
        name_zh = NAMES_ZH.get(iid, name_zh)
        leading = re.match(r"^([A-Za-z][A-Za-z0-9.&/’ –-]{1,21})\s+([\u3400-\u9fff].*)$", name_zh)
        if leading and leading.group(2) != "科技学院":
            abbreviation, name_zh = leading.groups()
            if name_en == name:
                name_en = abbreviation
        if iid == NORTHEASTERN_CHINA:
            name_en, name_zh = "NEU", "东北大学"
        name_en = DISPLAY_ABBREVIATIONS.get(iid, name_en)
        country = info["country_code"]
        region = "中国台湾" if country == "TW" else ("中" if country == "MO" else CC_ZH.get(country, country or "待核"))
        rows.append({"key": key, "id": iid, "ror": info.get("ror"), "name": name, "en": name_en, "zh": name_zh,
                     "country": country, "region": region, "records": corroborated, "years": years,
                     "publication_lower_bound": max(corroborated, counts[iid]), "topic_group_count": counts[iid],
                     "comparable": key in eligible, "score": value, "components": scores})
    rows.sort(key=lambda x: (-x["score"], -x["records"], x["name"], x["id"]))
    for i, row in enumerate(rows, 1):
        row["model_rank"] = i
    selection = [row for row in rows if row["comparable"]]
    for rank, row in enumerate(selection, 1):
        row["rank"] = rank
    top = selection[:8]
    for row in top:
        row["proof"] = [{"work_id": wid, "year": year, "title": title, "doi": doi, "citations": cites}
                        for cites, wid, year, title, doi in details[row["key"]]]
    base_keys = {x["key"] for x in top}
    sensitivity = {}
    scenario_ranks = {r["key"]: [r["rank"]] for r in top}

    def compare(label, score, overlaps):
        ordered = sorted(selection, key=lambda row: (-score(row), -row["records"], row["name"], row["id"]))
        overlaps[label] = len(base_keys & {row["key"] for row in ordered[:8]})
        for index, row in enumerate(ordered, 1):
            if row["key"] in scenario_ranks:
                scenario_ranks[row["key"]].append(index)

    for part, factor in weights.items():
        for delta in (-.05, .05):
            adjusted = {k: (v + delta if k == part else v * (1-factor-delta)/(1-factor))
                        for k, v in weights.items()}
            compare(f"{part}_{delta:+.2f}", lambda r: sum(w*r["components"][k] for k,w in adjusted.items()), sensitivity)
    frame_sensitivity = {}
    for source in ("keyword", "topic"):
        alt, alt_weights, *_ = score_frames(frames, {source: 1.0})
        compare(source, lambda r: sum(w*alt[k].get(r["key"],0) for k,w in alt_weights.items()), frame_sensitivity)
    year_sensitivity = {}
    for year in range(2021, 2026):
        remaining = {name: load_observations(batch, slug, config, omitted=year) for name, batch in batches.items()}
        alt, alt_weights, *_ = score_frames(remaining, mixture)
        compare(str(year), lambda r: sum(w*alt[k].get(r["key"],0) for k,w in alt_weights.items()), year_sensitivity)
    for row in top:
        row["byline_counts"] = {name: len(ids.get(row["key"], ())) for name, ids in frame_ids.items()}
        ranks = scenario_ranks[row["key"]]
        row["scenario_rank_range"] = [min(ranks), max(ranks)]
    cutoff_gap = top[-1]["score"] - selection[8]["score"] if len(selection) > 8 else None
    return {"index": config["index"], "name": config["name"], "slug": slug, "score_weights": weights,
            "sources": {name: {"filter": datasets[name][slug]["retrieval"]["filter"],
                               "observed": datasets[name][slug]["observed_paper_count"],
                               "design": datasets[name][slug]["retrieval"]["design"]}
                        for name in frames},
            "frame_weights": {"output":output_mix, "top10":cited_mix, "frontier":venue_mix,
                              "quality":quality_mix, "transfer":transfer_mix if "transfer" in orig else {}},
            "venue_method": venue_method, "transfer_method": transfer_method if "transfer" in orig else None,
            "sensitivity": sensitivity, "frame_sensitivity": frame_sensitivity, "year_sensitivity": year_sensitivity, "eligible_count": len(selection),
            "count_sources": count_sources, "excluded_by_title": {k: len(v) for k,v in excluded.items()}, "cutoff_gap": cutoff_gap, "minimum_top8_records": min(row["records"] for row in top),
            "top8": top, "rows": rows}


def display(row):
    label = " ".join(x for x in (row["en"], row["zh"]) if x)
    return f"中国台湾 · {label}" if row["country"] == "TW" else f'{label} ({row["region"]})'


def export_output(results):
    head = {slug: {k:v for k,v in item.items() if k != "rows"} for slug, item in results.items()}
    for item in head.values():
        for row in item["top8"]:
            if not (row["zh"] and row["en"]):
                raise ValueError(f"Missing bilingual name for {row['id']} {row['name']}")
            row["label"] = display(row)
    write_json(OUT / "高校定榜_72领域.json", head)
    write_json(RANK_FILE, head)
    with (OUT / "高校定榜_逐校与分项.csv").open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["页码","领域","核验名次","全样本估计名次","英文名","中文名","国家或地区","综合分","实际署名论文数",
                         "实际署名年份","高被引与产出","近期会刊或发文","引用质量","工程合作",
                         "OpenAlex ID","ROR","具备名次证据","五年发文量已证下限","主题分组全计数"])
        for item in results.values():
            rows = sorted(item["rows"], key=lambda r: (not r["comparable"], -r["score"], -r["records"],r["id"]))
            for row in rows:
                c = row["components"]
                writer.writerow([item["index"],item["name"],row.get("rank",""),row["model_rank"],row["en"],row["zh"],row["region"],
                                 f'{row["score"]:.6f}',row["records"]," ".join(map(str,row["years"])),
                                 *[format(c[k], ".6f") if k in c else "" for k in ("top10","frontier","quality","transfer")],
                                 row["id"],row["ror"],"是" if row["comparable"] else "署名覆盖不足",row["publication_lower_bound"],row["topic_group_count"]])
    multiple = [{ "a": a["slug"], "b": b["slug"], "overlap": overlap }
                for a, b in combinations(head.values(), 2)
                if (overlap := len({r["key"] for r in a["top8"]} & {r["key"] for r in b["top8"]})) >= 6]
    summary = {"fields": len(head), "seats": sum(len(r["top8"]) for r in head.values()),
               "university_field_scores": sum(len(r["rows"]) for r in results.values()),
               "ranked_university_fields": sum(sum(t["comparable"] for t in r["rows"]) for r in results.values()),
               "single_region": [r["slug"] for r in head.values() if len({x["country"] for x in r["top8"]}) == 1],
               "high_overlap_field_pairs": multiple,
               "minimum_top8_records": min(r["minimum_top8_records"] for r in head.values()),
               "minimum_weight_sensitivity": min(min(r["sensitivity"].values()) for r in head.values()),
               "venue_fallback": [x["slug"] for x in head.values() if x["venue_method"]=="近三年分数发文"],
               "no_transfer": [x["slug"] for x in head.values() if x["transfer_method"] and "transfer" not in x["score_weights"]],
               "broad_fields": sum("topic" in x["sources"] for x in head.values())}
    write_json(OUT / "高校定榜_验收.json", summary)
    print(json.dumps(summary, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial", action="store_true", help="Check without replacing release artifacts.")
    args = parser.parse_args()
    configs = read(OUT / "collection_config.json")
    datasets = {name: read(directory / "institution_metrics.json") for name, directory in FRAME_DIRS.items()
                if (directory / "institution_metrics.json").exists()}
    if len(configs) != 72 or set(datasets) != set(FRAME_DIRS) or any(set(data) != set(configs) for data in datasets.values()):
        raise ValueError("Scoring inputs must use the same 72 fields")
    results = {slug:evaluate(slug,config,datasets) for slug,config in configs.items()}
    if not args.trial:
        export_output(results)
    else:
        write_json(OUT / "release_trial.json", {
            slug: {key: value for key, value in result.items() if key != "rows"}
            for slug, result in results.items()})
        for item in results.values():
            print(item["slug"], item["minimum_top8_records"], min(item["sensitivity"].values()),
                  ", ".join(display(row) for row in item["top8"]), flush=True)


if __name__ == "__main__":
    main()

