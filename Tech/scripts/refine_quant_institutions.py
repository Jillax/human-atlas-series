#!/usr/bin/env python3
"""
Refined Quantitative Institution Ranking Engine (V2) for all 72 fields.
Fixes:
1. Exact topic_filters for fields that previously shared overly broad cache slugs
   (mining-geo, shipbuilding-marine, aero-engines, aeronautics, polar-water,
    precision-agri, applied-math, electronic-materials, packaging-power-semi, rf-radar).
2. Geometric dual-track scoring:
   Score = (recent_norm ** 0.65) * (((hist + 0.5) / (max_hist + 0.5)) ** 0.35)
   This mathematically suppresses recent paper-mill / citation-ring spikes that have 0 historical elite-venue base,
   without any manual country quotas or arbitrary blacklists.
3. Objective entity deduplication & non-academic filtering (exclude funding agencies, societies, companies,
   umbrella shells, and sub-labs that duplicate their parent university).
"""

import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
CACHE_60_DIR = ROOT / "web" / "data" / "cache_60"
RANK_CACHE_DIR = SCRIPTS_DIR / "cache_rankings"

sys.path.insert(0, str(SCRIPTS_DIR))
from fields_catalog_60 import FIELDS_60
from fields_catalog_v5 import FIELDS_V5
from fetch_v5_new_caches import NEW_V5_SPECS

BASE_URL = "https://api.openalex.org"
HEADERS = {"User-Agent": "GlobalTechAtlas72/5.2 (mailto:research@example.com)"}

# Override overly broad or shared topic_filters so each field measures its true domain
OVERRIDE_TOPIC_FILTERS = {
    "applied-math": "primary_topic.subfield.id:subfields/2604,title_and_abstract.search:differential equation|optimization|dynamical system|numerical|stochastic",
    "packaging-power-semi": "title_and_abstract.search:semiconductor packaging|chiplet|advanced packaging|silicon carbide|GaN power|IGBT|wide bandgap",
    "electronic-materials": "title_and_abstract.search:photoresist|silicon wafer|semiconductor material|epitaxy|dielectric|electronic chemical",
    "rf-radar": "title_and_abstract.search:phased array|radar|millimeter-wave|RF front-end|microwave amplifier|terahertz antenna",
    "aero-engines": "title_and_abstract.search:turbofan|gas turbine|jet engine|rocket propulsion|scramjet|turbomachinery",
    "aeronautics": "title_and_abstract.search:aerodynamics|aircraft|airfoil|flight control|hypersonic|aeroelastic",
    "mining-geo": "title_and_abstract.search:mining engineering|mineral processing|ore deposit|deep mining|flotation|rock mechanics",
    "shipbuilding-marine": "title_and_abstract.search:shipbuilding|naval architecture|marine engineering|hull|offshore platform|propeller",
    "polar-water": "title_and_abstract.search:polar|antarctic|arctic|ice sheet|glacier|icebreaker|permafrost",
    "precision-agri": "title_and_abstract.search:precision agriculture|smart farming|agricultural robot|autonomous tractor|variable rate",
    "analytical-physical-chem": "primary_topic.subfield.id:subfields/1602|subfields/1606,title_and_abstract.search:spectroscopy|chromatography|mass spectrometry|electrochemistry|catalysis",
}

UMBRELLA_OR_NON_ACADEMIC_IDS = {
    "I19820366",   # Chinese Academy of Sciences (umbrella)
    "I4210165038", # University of Chinese Academy of Sciences (duplicate umbrella)
    "I1294671590", # CNRS (umbrella)
    "I149899117",  # Max Planck Society (umbrella)
    "I1305996414", # Helmholtz Association (umbrella)
    "I1313323035", # Russian Academy of Sciences (umbrella)
    "I134820265",  # CSIC (umbrella)
    "I154526488",  # Inserm (umbrella)
    "I2803209242", # University of California System (umbrella)
    "I4210145360", # Ministry of Education of China
    "I4210151720", # Fraunhofer Society (umbrella)
    "I2802496472", # Ministry of Agriculture and Rural Affairs
    "I4210139040", # Ministry of Natural Resources
    "I1344073410", # Howard Hughes Medical Institute (funding org, not university/lab)
    "I4210114115", # IBM Research - Thomas J. Watson (company lab)
    "I1341412227", # IBM (company)
    "I1291425158", # Google (company)
    "I4210128588", # American Ceramic Society (society)
    "I1314696892", # USDA (umbrella department, keep ARS or merge)
    "I4210129760", # CEA Cadarache (sub-lab of CEA)
    "I4210133470", # CEA Grenoble (sub-lab of CEA)
    "I4210103961", # Center for Organic Photonics and Electronics Research, Kyushu Univ (sub-lab)
    "I4210122026", # Lamont-Doherty Earth Observatory (sub-lab of Columbia)
    "I4210144028", # Cooperative Institute for Research in Environmental Sciences (sub-lab of CU Boulder)
    "I4210115145", # Culham Campus (duplicate of Culham Centre for Fusion Energy)
    "I4210160442", # Shenyang National Laboratory for Materials Science (sub-lab of IMR/CAS)
    "I4210131919", # Bureau of Economic Geology (sub-lab of UT Austin)
}

CS_AREAS = {
    "ai-ml": {"aaai", "ijcai", "icml", "iclr", "nips", "acl", "emnlp", "naacl"},
    "cv-graphics": {"cvpr", "eccv", "iccv", "siggraph", "siggraph-asia", "eurographics", "vis", "vr"},
    "software-systems": {"osdi", "sosp", "eurosys", "fast", "usenixatc", "asplos", "pldi", "popl", "icse", "fse", "sigmod", "vldb"},
    "cloud-computing": {"sigcomm", "nsdi", "osdi", "sosp", "eurosys", "hpdc", "sigmetrics"},
    "industrial-software": {"dac", "iccad", "cav", "emsoft"},
    "hpc": {"sc", "hpca", "ics", "hpdc", "isca", "micro"},
    "telecom-5g": {"mobicom", "mobisys", "sensys", "sigcomm", "imc"},
    "cybersecurity": {"ccs", "oakland", "usenixsec", "ndss", "crypto", "eurocrypt"},
    "robotics": {"icra", "iros", "rss"},
}

CC_ZH = {
    "US": "美", "CN": "中", "GB": "英", "DE": "德", "JP": "日", "FR": "法",
    "CH": "瑞士", "NL": "荷", "CA": "加", "KR": "韩", "SG": "新", "AU": "澳",
    "SE": "瑞典", "DK": "丹", "NO": "挪", "FI": "芬", "BE": "比", "IT": "意",
    "ES": "西", "IL": "以", "RU": "俄", "IN": "印", "AT": "奥", "HK": "中",
    "TW": "中", "SA": "沙", "BR": "巴", "PL": "波", "CZ": "捷", "IE": "爱",
    "PT": "葡", "NZ": "新西", "ZA": "南非", "GR": "希", "TR": "土", "IR": "伊",
    "MY": "马", "EG": "埃", "HR": "克罗地亚",
}

from build_quant_institutions import (
    CSR_CC_HINTS, CSR_TO_OA_NAME, EXTRA_TOPIC_FILTERS,
    fetch_json, load_csrankings, batch_inst_meta,
)

def is_valid_inst_v2(name: str, iid: str, m: dict) -> bool:
    if iid in UMBRELLA_OR_NON_ACADEMIC_IDS:
        return False
    if m.get("type") == "company":
        return False
    low = name.lower()
    if any(bad in low for bad in (
        "state key laboratory", "ministry of ", "national key laboratory",
        "key laboratory of ", "howard hughes medical", "society"
    )):
        return False
    return True


def main():
    old_map = {f["slug"]: f for f in FIELDS_60}
    v5_map = {s["slug"]: s for s in NEW_V5_SPECS}

    oa_recent_path = RANK_CACHE_DIR / "openalex_recent_2016_2025.json"
    oa_recent_cache = json.loads(oa_recent_path.read_text(encoding="utf-8"))
    meta_path = RANK_CACHE_DIR / "openalex_inst_meta.json"
    meta_cache = json.loads(meta_path.read_text(encoding="utf-8"))

    # Re-fetch the 11 overridden fields with clean topic_filters
    for slug, tf in OVERRIDE_TOPIC_FILTERS.items():
        flt = f"publication_year:2016-2025,type:article|book-chapter,is_retracted:false,citation_normalized_percentile.is_in_top_1_percent:true,{tf}"
        url = f"{BASE_URL}/works?" + urllib.parse.urlencode({"filter": flt, "group_by": "authorships.institutions.id", "per-page": 50})
        d = fetch_json(url)
        tot = d.get("meta", {}).get("count", 0)
        tier = "top1%"
        if tot < 80:
            flt = f"publication_year:2016-2025,type:article|book-chapter,is_retracted:false,citation_normalized_percentile.is_in_top_10_percent:true,{tf}"
            url = f"{BASE_URL}/works?" + urllib.parse.urlencode({"filter": flt, "group_by": "authorships.institutions.id", "per-page": 50})
            d = fetch_json(url)
            tot = d.get("meta", {}).get("count", 0)
            tier = "top10%"
        oa_recent_cache[slug] = {"total": tot, "tier": tier, "inst_groups": d.get("group_by", [])}
        print(f"[Override] {slug}: {tier}, total={tot}", flush=True)
        time.sleep(0.12)

    oa_recent_path.write_text(json.dumps(oa_recent_cache, ensure_ascii=False, indent=2), encoding="utf-8")

    all_ids = set()
    for obj in oa_recent_cache.values():
        for g in obj.get("inst_groups", []):
            iid = (g.get("key") or "").split("/")[-1]
            if iid:
                all_ids.add(iid)
    batch_inst_meta(sorted(all_ids), meta_cache)
    meta_path.write_text(json.dumps(meta_cache, ensure_ascii=False, indent=2), encoding="utf-8")

    csr_scores = load_csrankings()
    results = {}

    for f in FIELDS_V5:
        slug = f["slug"]
        hist_counts = defaultdict(int)
        for cs in f["cache_slugs"]:
            p = CACHE_60_DIR / f"{cs}.json"
            if p.exists():
                cd = json.loads(p.read_text(encoding="utf-8"))
                for g in cd.get("inst_groups", []):
                    iid = (g.get("key") or "").split("/")[-1]
                    if iid:
                        hist_counts[iid] += g.get("count", 0)

        if slug in CS_AREAS:
            csr_dict = csr_scores[slug]
            hist_by_name = {}
            cc_by_name = {}
            for iid, cnt in hist_counts.items():
                m = meta_cache.get(iid, {})
                nm = m.get("display_name", "")
                if nm and is_valid_inst_v2(nm, iid, m):
                    hist_by_name[nm] = hist_by_name.get(nm, 0) + cnt
                    cc_by_name[nm] = m.get("country_code", "")

            combined = defaultdict(lambda: {"csr": 0.0, "hist": 0, "cc": ""})
            for dept, val in csr_dict.items():
                if dept == "Chinese Academy of Sciences":
                    continue
                nm = CSR_TO_OA_NAME.get(dept, dept)
                combined[nm]["csr"] += val
                if dept in CSR_CC_HINTS:
                    combined[nm]["cc"] = CSR_CC_HINTS[dept]
            for nm, cnt in hist_by_name.items():
                combined[nm]["hist"] += cnt
                if not combined[nm]["cc"]:
                    combined[nm]["cc"] = cc_by_name.get(nm, "")

            max_c = max((v["csr"] for v in combined.values()), default=1.0) or 1.0
            max_h = max((v["hist"] for v in combined.values()), default=1) or 1
            scored = []
            for nm, v in combined.items():
                if v["csr"] <= 0:
                    continue
                r_norm = v["csr"] / max_c
                h_norm = (v["hist"] + 1.0) / (max_h + 1.0)
                sc = (r_norm ** 0.65) * (h_norm ** 0.35)
                cc = v["cc"] or "US"
                scored.append((sc, v["csr"], v["hist"], nm, cc))
            scored.sort(reverse=True)
            results[slug] = {
                "method": "65% CSRankings (2016-2026) x 35% OpenAlex (1950-2024) 几何加权",
                "top8": [
                    {"name": nm, "cc": cc, "cc_zh": CC_ZH.get(cc, cc), "score": round(sc, 3), "recent": round(c, 1), "hist": h}
                    for sc, c, h, nm, cc in scored[:8]
                ],
            }
        else:
            rec_obj = oa_recent_cache[slug]
            rec_counts = {}
            for g in rec_obj.get("inst_groups", []):
                iid = (g.get("key") or "").split("/")[-1]
                if iid:
                    rec_counts[iid] = g.get("count", 0)
            valid = []
            for iid in set(rec_counts.keys()) | set(hist_counts.keys()):
                m = meta_cache.get(iid, {})
                nm = m.get("display_name", iid)
                if is_valid_inst_v2(nm, iid, m):
                    valid.append(iid)
            max_r = max((rec_counts.get(i, 0) for i in valid), default=1) or 1
            max_h = max((hist_counts.get(i, 0) for i in valid), default=1) or 1
            scored = []
            for iid in valid:
                r = rec_counts.get(iid, 0)
                h = hist_counts.get(iid, 0)
                # Geometric scoring: suppresses 0-hist paper-mill spikes
                r_norm = (r + 0.5) / (max_r + 0.5)
                h_norm = (h + 0.5) / (max_h + 0.5)
                sc = (r_norm ** 0.65) * (h_norm ** 0.35)
                m = meta_cache.get(iid, {})
                nm = m.get("display_name", iid)
                cc = m.get("country_code", "?")
                scored.append((sc, r, h, nm, cc))
            scored.sort(reverse=True)
            results[slug] = {
                "method": f"65% OpenAlex 2016-2025 ({rec_obj['tier']}, n={rec_obj['total']}) x 35% OpenAlex 1950-2024 几何加权",
                "top8": [
                    {"name": nm, "cc": cc, "cc_zh": CC_ZH.get(cc, cc), "score": round(sc, 3), "recent": r, "hist": h}
                    for sc, r, h, nm, cc in scored[:8]
                ],
            }

    out_path = RANK_CACHE_DIR / "quant_top8_all72.json"
    out_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Updated V2 quantitative rankings for", len(results), "fields.")


if __name__ == "__main__":
    main()
