"""Export the public scoring inputs from the workspace's current atlas releases."""
import argparse
import json
import math
import re
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for project in ("Tech", "humanities"):
    sys.path.insert(0, str(ROOT / project / "scripts"))

from build_v4_data import SOVIET_TRACK_A_FLOOR, FIELDS_V4  # noqa: E402
from empirical_track_b import EMPIRICAL_TRACK_B, _wipo_dict  # noqa: E402
import build_humanities_data as humanities_model  # noqa: E402
from catalog_72 import FIELDS_72  # noqa: E402
from build_72_data import NEW12_PROFILES  # noqa: E402
from canon_prizes_2026 import EXTERNAL_POOLS, FIELD_EXTERNAL_BINDINGS  # noqa: E402
from qs_subject_rankings_2025 import (  # noqa: E402
    FIELD_TO_QS, NO_QS_BROAD_MISMATCH, compute_openalex_inst_shares, compute_qs_shares,
)
from scimago_scopus_2024 import compute_scimago_shares  # noqa: E402


def read(path):
    return json.loads((ROOT / path).read_bytes())


def technology():
    fields = read("Tech/web/data/full_60_data.json")["fields"]
    histories = read("Tech/scripts/cache_rankings/history_top8_all72.json")
    frontier = read("Tech/scripts/cache_rankings/frontier_top8_all72.json")
    catalog = {field["slug"]: field for field in FIELDS_V4}
    sources = ROOT / "Tech/web/data/cache_60"
    soviet = read("Tech/web/data/cache_soviet_60.json")
    for field in fields:
        slug = field["slug"]
        components = EMPIRICAL_TRACK_B.get(slug, {}).get("components", [])
        total_weight = sum(item["weight"] for item in components)
        assert bool(components) == bool(field["weights"]["industry"]), slug
        science = []
        for name in catalog[slug]["cache_slugs"]:
            path = sources / f"{name}.json"
            if path.exists():
                cache = json.loads(path.read_bytes())
                science.append({
                    "name": name, "tier": cache.get("tier"),
                    "count": cache.get("total"),
                    "groups": {item["key"].rsplit("/", 1)[-1].upper(): item["count"]
                               for item in cache["country_groups"]
                               if re.fullmatch(r"[A-Za-z]{2}", item["key"].rsplit("/", 1)[-1])},
                })
        soviet_inputs = [
            {"name": part, **{key: soviet[part].get(key) for key in (
                "western_1950_1991_total", "western_1950_1991_by_cc", "soviet_flagship_cited20",
            )}}
            for part in catalog[slug]["cache_slugs"] if part in soviet
        ]
        industry = []
        for item in components:
            values = item["values"] | (_wipo_dict(item["wipo_key"]) if item.get("wipo_key") else {})
            industry.append({
                "name": item["label"], "weight": item["weight"] / total_weight,
                "denominator": item.get("total") or sum(values.values()),
                "values": values, "wipo": item.get("wipo_key"),
            })
        recent = frontier[slug]
        yield {
            **{key: field[key] for key in ("index", "slug", "name_zh", "domain_zh", "weights", "top5")},
            "science": science, "sovietInputs": soviet_inputs, "sovietFloor": SOVIET_TRACK_A_FLOOR.get(slug),
            "industry": industry, "history": histories[slug],
            "recent": {key: recent[key] for key in ("score_weights", "frame_weights",
                         "venue_method", "transfer_method", "count_sources", "sources")},
        }


def humanities_spec(slug, profile, domain, added):
    research, impact, institutions, subweights, _ = humanities_model.PROFILE_META[profile]
    cache_main = humanities_model.CACHE_V3_DIR / f"{slug}.json"
    fallback_dir = humanities_model.CACHE_DIR if added else HUMANITIES_CACHE_PATHS.get(slug, humanities_model.CACHE_DIR)
    fallback = fallback_dir / f"{slug}.json"
    if cache_main.exists():
        cache = json.loads(cache_main.read_bytes())
        weights = [(name, weight, cache.get(f"{key}_total", 0))
                   for name, key, weight in zip(
                       ("核心期刊论文", "图书与专著", "非英语成果", "全球前 1% 成果"),
                       ("articles", "books", "non_en", "top1pct"), subweights)
                   if cache.get(f"{key}_groups")]
        total = sum(row[1] for row in weights)
        openalex = [(name, weight / total, count) for name, weight, count in weights] if total else []
        topics = cache.get("topic_ids", [])
    else:
        cache = json.loads(fallback.read_bytes()) if fallback.exists() else {}
        openalex = [("备用文献分组", 1, cache.get("total_cited15", 0))] if cache.get("country_groups") else []
        topics = cache.get("topic_ids", [])
    oa_sh = humanities_model.load_openalex_track(slug, None, fallback_dir, subweights)[2]
    sep_primary = ({"postmodern-french-theory", "marxist-critical-philosophy"} if added else
                   {"continental-philosophy", "postmodern-french-theory", "marxist-critical-philosophy", "east-asian-philosophy"})
    sep_secondary = ({"eco-philosophy-anthropocene"} if added else
                     {"analytic-philosophy", "political-philosophy", "philosophy-of-science", "ethics-bioethics", "eco-philosophy-anthropocene"})
    sep = SEP_DATA.get(slug, {}).get("shares") if slug in sep_primary | sep_secondary else None
    if sep and oa_sh:
        sep_weight = .30 if slug == "east-asian-philosophy" else .60 if slug in sep_primary else .35
        research_mix = [("OpenAlex", 1 - sep_weight), ("斯坦福哲学百科（SEP）", sep_weight)]
    elif profile.startswith("social_") and oa_sh and compute_scimago_shares(slug, domain):
        scimago = .20 if profile == "social_basic" else .30
        research_mix = [("OpenAlex", 1 - scimago), ("SCImago / Scopus", scimago)]
    else:
        research_mix = [("OpenAlex", 1)] if oa_sh else []

    bindings = [(tag, weight) for pool, weight, tag in FIELD_EXTERNAL_BINDINGS.get(slug, [])
                if EXTERNAL_POOLS.get(pool)]
    external_total = sum(weight for _, weight in bindings)
    has_canon = bool(sep or humanities_model.load_openalex_top1pct(slug) or oa_sh)
    external = ((.50 if slug in {"analytic-philosophy", "political-philosophy", "philosophy-of-science",
                                "ethics-bioethics", "eco-philosophy-anthropocene"} else .80)
                if external_total and has_canon else (1 if external_total else 0))
    impact_mix = [(tag, external * weight / external_total) for tag, weight in bindings]
    if has_canon:
        label = ("SEP 35% + OpenAlex 65%" if slug == "east-asian-philosophy" and sep else
                 "SEP 学术经典" if sep else "OpenAlex 全球前 1% 学术经典或研究分布")
        impact_mix.append((label, 1 - external))

    institute_mix = []
    if compute_openalex_inst_shares(slug):
        institute_mix.append(("OpenAlex Top 50 高校与独立研究机构", .75))
    if slug not in NO_QS_BROAD_MISMATCH and compute_qs_shares(slug):
        institute_mix.append(("QS 2025 学科 Top 30", .25))
    institute_total = sum(weight for _, weight in institute_mix)
    return {
        "weights": [research, impact, institutions], "research": research_mix, "openalex": openalex,
        "impact": impact_mix, "institutions": [(name, weight / institute_total) for name, weight in institute_mix],
        "qsTopics": FIELD_TO_QS.get(slug, []) if any(name.startswith("QS") for name, _ in institute_mix) else [],
        "topicIds": topics, "sovietFloor": humanities_model.SOVIET_TRACK_A_FLOOR.get(slug),
    }


def humanities():
    legacy = {field["slug"]: field for field in read("humanities/web/data/full_96_data.json")["fields"]}
    current = {field["slug"]: field for field in read("humanities/web/data/full_72_data.json")["fields"]}
    for config in FIELDS_72:
        slug = config["slug"]
        field = current[slug]
        rates = [int(value) for value in re.findall(r"(\d+)%", field["track_label"])]
        assert len(rates) == 3 and sum(rates) == 100, slug
        if config.get("is_new12") and slug in NEW12_PROFILES:
            sources = [{
                "name": field["name_zh"], "weight": 1,
                "model": humanities_spec(slug, NEW12_PROFILES[slug], config["domain_zh"], True),
            }]
        else:
            inputs = [legacy[key] for key in config["sources"] if key in legacy]
            primary = max(1, inputs[0]["kpis"]["total_works"])
            sources = []
            for index, item in enumerate(inputs):
                published = item["weights"]
                profile = next(name for name, levels in humanities_model.PROFILE_META.items()
                               if round(100 * levels[0]) == published["science"])
                count = item["kpis"]["total_works"]
                weight = 1 if index == 0 else max(.35, min(.8, math.sqrt(count / primary)))
                sources.append({"name": item["name_zh"], "slug": item["slug"], "weight": weight,
                                "count": count, "source": item["industry_source"],
                                "model": humanities_spec(item["slug"], profile, item["domain_zh"], False)})
        yield {**{key: field[key] for key in ("index", "slug", "name_zh", "domain_zh", "top5")},
               "rates": rates, "source": field["industry_source"], "inputs": sources}


def china():
    data = read("china/web/data/full_60_data.json")
    audit = read("china/scripts/parts/codex_representative_audit_2024.json")
    js = (ROOT / "china/web/js/provinces_meta.js").read_text(encoding="utf8")
    provinces = {adcode: [name, code] for adcode, code, name in
                 re.findall(r'"(\d{6})": \{ code: "(\w+)", short: "[^"]+", name: "([^"]+)"', js)}
    assert len(provinces) == 34
    for field in data["fields"]:
        record = audit["entries"].get(field["slug"], {})
        rows = record.get("records", [])
        yield {
            **{key: field[key] for key in (
                "index", "slug", "name_zh", "domain_zh", "metric_label", "source_ref", "source_status",
                "metric_scope", "scope_note", "share_basis", "unallocated_share", "composite_method", "provinces",
            )},
            "pending": field["slug"] in data["pending_quant_review"],
            "denominator": record.get("total_cny") or record.get("denominator"),
            "unit": "人民币元" if rows else record.get("unit"),
            "selection": record.get("selection_rule"), "provinceNames": provinces,
            "raw": record.get("province_values_cny") or record.get("province_values"),
            "records": [{key: row.get(key) for key in ("code", "name", "province_code", "original_value",
                                                       "original_unit", "revenue_cny", "source_url", "period")}
                        for row in rows],
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    atlas = read("humanities/web/data/atlas_fields.json")
    caucuses = read("congress/atlas/data/atlas.json")
    top = read("congress/top20/rankings.json")
    history_inputs = runpy.run_path(str(ROOT / "congress/top20/build.py"))["INSTITUTIONAL_DATA"]
    for row in top["candidates"]:
        years, succession = history_inputs.get(row["id"], (15, 65))
        row.update({"yearsActive": years, "successionScore": succession})
    factors = read("china/scripts/parts/codex_raw_2024.json")
    data = {
        "tech": list(technology()), "humanities": list(humanities()), "china": list(china()),
        "academic": atlas, "caucuses": caucuses, "historical": top,
        "chinaFactors": {
            key: {field: factors[key].get(field) for field in (
                "year", "indicator_name", "national_total", "values", "unit", "source_url",
            )}
            for key in ("crude_oil", "natural_gas", "crude_refining")
        },
    }
    assert tuple(len(data[key]) for key in ("tech", "humanities", "china", "academic")) == (72, 72, 60, 153)
    assert len(caucuses["metrics"]) == len(top["axes"]) == 8
    assert sum(axis["weight"] for axis in top["axes"]) == 100
    args.output.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf8")


if __name__ == "__main__":
    SEP_DATA = read("humanities/web/data/cache_sep_canon.json")
    HUMANITIES_CACHE_PATHS = {
        cfg["slug"]: humanities_model.CACHE_DIR if cfg.get("is_legacy_60", True) else humanities_model.CACHE_96_DIR
        for cfg in humanities_model.FIELDS_96
    }
    main()
