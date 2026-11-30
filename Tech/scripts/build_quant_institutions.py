#!/usr/bin/env python3
"""
Quantitative Institution Ranking Engine for all 72 fields of 《人类现代科技史 (1950-2026)》.

Data Sources (100% reproducible, zero manual country quotas):
1. Computer Science & AI fields (9 fields):
   - 60% CSRankings (2016-2026 top-venue fractional adjustedcount)
   - 40% OpenAlex 1950-2024 elite-venue historical foundation (cache_60)
2. All other Science, Engineering, Energy, Bio-Med, Agri-Earth fields (63 fields):
   - 60% OpenAlex 2016-2025 high-impact (Top 1% FWCI; fallback Top 10% if <80 works)
   - 40% OpenAlex 1950-2024 elite-venue historical foundation (cache_60)

Objective Entity Filtering (no country bias):
- Exclude commercial companies (type == 'company'), which belong to the right column (industry_giants).
- Exclude umbrella national/system shells (CAS umbrella, UCAS duplicate, CNRS umbrella, Max Planck Society umbrella,
  Helmholtz umbrella, RAS umbrella, CSIC umbrella, Inserm, UC System, Fraunhofer umbrella) and sub-university
  'State Key Laboratory' / 'Ministry of ...' duplicates so each entry is a distinct university or specific lab/institute.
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
RANK_CACHE_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(SCRIPTS_DIR))
from fields_catalog_60 import FIELDS_60
from fields_catalog_v5 import FIELDS_V5
from fetch_v5_new_caches import NEW_V5_SPECS

BASE_URL = "https://api.openalex.org"
HEADERS = {"User-Agent": "GlobalTechAtlas72/5.1 (mailto:research@example.com)"}

UMBRELLA_IDS = {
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
    "I2799886695", # CEA (French umbrella, keep? actually CEA is specific nuclear/tech agency)
}
# Keep CEA as it's a specific nuclear/tech agency, remove from umbrella:
UMBRELLA_IDS.discard("I2799886695")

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

# Fallback topic filters for v4/v5 slugs not directly in FIELDS_60 or NEW_V5_SPECS
EXTRA_TOPIC_FILTERS = {
    "uhv-smart-grid": "title_and_abstract.search:ultra-high voltage|smart grid|HVDC|power grid|microgrid",
    "crop-science": "primary_topic.subfield.id:subfields/1102,title_and_abstract.search:crop|breeding|rice|wheat|maize|genomic",
    "precision-agri": "title_and_abstract.search:precision agriculture|smart farming|agricultural robot|variable rate|crop monitoring",
    "livestock-aquaculture": "primary_topic.subfield.id:subfields/1103|subfields/1104",
    "food-science": "primary_topic.subfield.id:subfields/1106",
    "climate-meteorology": "primary_topic.subfield.id:subfields/1902",
    "geology-seismology": "primary_topic.subfield.id:subfields/1908",
    "polar-water": "primary_topic.subfield.id:subfields/2312",
}

CC_ZH = {
    "US": "美", "CN": "中", "GB": "英", "DE": "德", "JP": "日", "FR": "法",
    "CH": "瑞士", "NL": "荷", "CA": "加", "KR": "韩", "SG": "新", "AU": "澳",
    "SE": "瑞典", "DK": "丹", "NO": "挪", "FI": "芬", "BE": "比", "IT": "意",
    "ES": "西", "IL": "以", "RU": "俄", "IN": "印", "AT": "奥", "HK": "中",
    "TW": "中", "SA": "沙", "BR": "巴", "PL": "波", "CZ": "捷", "IE": "爱",
    "PT": "葡", "NZ": "新西", "ZA": "南非", "GR": "希", "TR": "土", "IR": "伊",
}

# Map CSRankings dept names to OpenAlex-style clean display & country
CSR_CC_HINTS = {
    "Tsinghua University": "CN", "Peking University": "CN", "Zhejiang University": "CN",
    "Shanghai Jiao Tong University": "CN", "Nanjing University": "CN", "USTC": "CN",
    "HUST": "CN", "Harbin Institute of Technology": "CN", "Fudan University": "CN",
    "Renmin University of China": "CN", "Beihang University": "CN", "Sun Yat-sen University": "CN",
    "University of Electronic Science and Technology of China": "CN", "Xidian University": "CN",
    "Beijing University of Posts and Telecommunications": "CN",
    "Chinese University of Hong Kong": "CN", "HKUST": "CN", "University of Hong Kong": "CN",
    "City University of Hong Kong": "CN", "Hong Kong Polytechnic University": "CN",
    "National University of Singapore": "SG", "Nanyang Technological University": "SG",
    "KAIST": "KR", "Seoul National University": "KR", "POSTECH": "KR",
    "University of Tokyo": "JP", "Kyoto University": "JP",
    "ETH Zurich": "CH", "EPFL": "CH",
    "TU Munich": "DE", "CISPA Helmholtz Center": "DE", "Ruhr-University Bochum": "DE",
    "Max Planck Institute": "DE", "RWTH Aachen": "DE", "TU Darmstadt": "DE",
    "University of Oxford": "GB", "University of Cambridge": "GB", "Imperial College London": "GB",
    "University College London": "GB", "University of Edinburgh": "GB",
    "Delft University of Technology": "NL", "University of Amsterdam": "NL",
    "KTH Royal Institute of Technology": "SE", "Aalto University": "FI",
    "KU Leuven": "BE", "Politecnico di Milano": "IT",
    "University of Toronto": "CA", "University of Waterloo": "CA", "McGill University": "CA",
    "University of British Columbia": "CA", "Universite de Montreal": "CA",
    "Tel Aviv University": "IL", "Technion": "IL", "Hebrew University of Jerusalem": "IL",
    "Weizmann Institute of Science": "IL",
    "Carnegie Mellon University": "US", "Stanford University": "US",
    "Massachusetts Inst. of Technology": "US", "Univ. of California - Berkeley": "US",
    "Univ. of Illinois at Urbana-Champaign": "US", "Georgia Institute of Technology": "US",
    "University of Michigan": "US", "Univ. of California - San Diego": "US",
    "University of Washington": "US", "Cornell University": "US", "Princeton University": "US",
    "University of Pennsylvania": "US", "University of Texas at Austin": "US",
    "Columbia University": "US", "Harvard University": "US", "Purdue University": "US",
    "Univ. of Maryland - College Park": "US", "New York University": "US",
    "Univ. of California - Los Angeles": "US", "Univ. of California - Riverside": "US",
    "Univ. of Southern California": "US", "Pennsylvania State University": "US",
    "Northeastern University": "US", "University of Wisconsin - Madison": "US",
    "University of Chicago": "US", "Duke University": "US", "Yale University": "US",
    "Caltech": "US", "Johns Hopkins University": "US", "Northwestern University": "US",
}

# Normalize CSRankings dept names to match OpenAlex display_name for merging
CSR_TO_OA_NAME = {
    "Massachusetts Inst. of Technology": "Massachusetts Institute of Technology",
    "Univ. of California - Berkeley": "University of California, Berkeley",
    "Univ. of Illinois at Urbana-Champaign": "University of Illinois Urbana-Champaign",
    "Univ. of California - San Diego": "University of California, San Diego",
    "Univ. of California - Los Angeles": "University of California, Los Angeles",
    "Univ. of California - Riverside": "University of California, Riverside",
    "Univ. of Southern California": "University of Southern California",
    "Univ. of Maryland - College Park": "University of Maryland, College Park",
    "TU Munich": "Technical University of Munich",
    "USTC": "University of Science and Technology of China",
    "HUST": "Huazhong University of Science and Technology",
    "HKUST": "Hong Kong University of Science and Technology",
    "ETH Zurich": "ETH Zurich",
    "EPFL": "École Polytechnique Fédérale de Lausanne",
    "KAIST": "Korea Advanced Institute of Science and Technology",
    "CISPA Helmholtz Center": "CISPA Helmholtz Center for Information Security",
}


def fetch_json(url: str, retries: int = 3) -> dict:
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(1.5 * (attempt + 1))


def load_csrankings() -> dict[str, dict[str, float]]:
    csv_path = RANK_CACHE_DIR / "csrankings_author_info.csv"
    if not csv_path.exists():
        url = "https://raw.githubusercontent.com/emeryberger/CSrankings/gh-pages/generated-author-info.csv"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            csv_path.write_bytes(r.read())
    res = {slug: defaultdict(float) for slug in CS_AREAS}
    with csv_path.open("r", encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            if not 2016 <= int(row["year"]) <= 2026:
                continue
            area = row["area"]
            adj = float(row["adjustedcount"])
            dept = row["dept"]
            for slug, aset in CS_AREAS.items():
                if area in aset:
                    res[slug][dept] += adj
    return res


def is_valid_inst(name: str, iid: str, m: dict) -> bool:
    if iid in UMBRELLA_IDS:
        return False
    if m.get("type") == "company":
        return False
    low = name.lower()
    if any(bad in low for bad in ("state key laboratory", "ministry of ", "national key laboratory", "key laboratory of ")):
        return False
    return True


def batch_inst_meta(inst_ids: list[str], meta_cache: dict) -> None:
    missing = [i for i in inst_ids if i and i not in meta_cache]
    for start in range(0, len(missing), 50):
        chunk = "|".join(missing[start:start + 50])
        url = f"{BASE_URL}/institutions?" + urllib.parse.urlencode({
            "filter": f"openalex_id:{chunk}",
            "select": "id,display_name,country_code,type",
            "per-page": 50,
        })
        d = fetch_json(url)
        for item in d.get("results", []):
            iid = item["id"].split("/")[-1]
            meta_cache[iid] = item
        time.sleep(0.1)


def main():
    old_map = {f["slug"]: f for f in FIELDS_60}
    v5_map = {s["slug"]: s for s in NEW_V5_SPECS}

    oa_recent_cache_path = RANK_CACHE_DIR / "openalex_recent_2016_2025.json"
    oa_recent_cache = json.loads(oa_recent_cache_path.read_text(encoding="utf-8")) if oa_recent_cache_path.exists() else {}

    meta_cache_path = RANK_CACHE_DIR / "openalex_inst_meta.json"
    meta_cache = json.loads(meta_cache_path.read_text(encoding="utf-8")) if meta_cache_path.exists() else {}

    print("Loading CSRankings 2016-2026...")
    csr_scores = load_csrankings()

    # Fetch missing recent OpenAlex stats for non-CS fields (and CS fields for reference)
    for idx, f in enumerate(FIELDS_V5, 1):
        slug = f["slug"]
        if slug in oa_recent_cache:
            continue
        tf = EXTRA_TOPIC_FILTERS.get(slug)
        if not tf:
            if slug in old_map:
                tf = old_map[slug]["topic_filter"]
            elif slug in v5_map:
                tf = v5_map[slug]["topic_filter"]
            elif f["cache_slugs"][0] in old_map:
                tf = old_map[f["cache_slugs"][0]]["topic_filter"]
            elif f["cache_slugs"][0] in v5_map:
                tf = v5_map[f["cache_slugs"][0]]["topic_filter"]
        if not tf:
            print(f"WARNING: no topic_filter for {slug}")
            oa_recent_cache[slug] = {"total": 0, "tier": "none", "inst_groups": []}
            continue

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
        oa_recent_cache[slug] = {
            "total": tot,
            "tier": tier,
            "inst_groups": d.get("group_by", []),
        }
        print(f"[{idx:02d}/72] Fetched {slug} ({tier}, total={tot})", flush=True)
        time.sleep(0.12)

    oa_recent_cache_path.write_text(json.dumps(oa_recent_cache, ensure_ascii=False, indent=2), encoding="utf-8")

    # Collect all institution IDs to resolve metadata
    all_ids = set()
    for slug, obj in oa_recent_cache.items():
        for g in obj.get("inst_groups", []):
            iid = (g.get("key") or "").split("/")[-1]
            if iid:
                all_ids.add(iid)
    for f in FIELDS_V5:
        for cs in f["cache_slugs"]:
            p = CACHE_60_DIR / f"{cs}.json"
            if p.exists():
                cd = json.loads(p.read_text(encoding="utf-8"))
                for g in cd.get("inst_groups", []):
                    iid = (g.get("key") or "").split("/")[-1]
                    if iid:
                        all_ids.add(iid)

    print(f"Resolving metadata for {len(all_ids)} institutions...")
    batch_inst_meta(sorted(all_ids), meta_cache)
    meta_cache_path.write_text(json.dumps(meta_cache, ensure_ascii=False, indent=2), encoding="utf-8")

    # Compute quantitative Top 8 for every field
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
            # 60% CSRankings 2016-2026 + 40% OpenAlex 1950-2024 historical
            csr_dict = csr_scores[slug]
            # Map OpenAlex hist by display_name
            hist_by_name = {}
            cc_by_name = {}
            for iid, cnt in hist_counts.items():
                m = meta_cache.get(iid, {})
                nm = m.get("display_name", "")
                if nm and is_valid_inst(nm, iid, m):
                    hist_by_name[nm] = hist_by_name.get(nm, 0) + cnt
                    cc_by_name[nm] = m.get("country_code", "")

            combined = defaultdict(lambda: {"csr": 0.0, "hist": 0, "cc": ""})
            for dept, val in csr_dict.items():
                if dept in ("Chinese Academy of Sciences",):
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
                sc = 0.60 * (v["csr"] / max_c) + 0.40 * (v["hist"] / max_h)
                cc = v["cc"] or "US"
                scored.append((sc, v["csr"], v["hist"], nm, cc))
            scored.sort(reverse=True)
            results[slug] = {
                "method": "60% CSRankings (2016-2026) + 40% OpenAlex (1950-2024)",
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
                if is_valid_inst(nm, iid, m):
                    valid.append(iid)
            max_r = max((rec_counts.get(i, 0) for i in valid), default=1) or 1
            max_h = max((hist_counts.get(i, 0) for i in valid), default=1) or 1
            scored = []
            for iid in valid:
                r = rec_counts.get(iid, 0)
                h = hist_counts.get(iid, 0)
                sc = 0.60 * (r / max_r) + 0.40 * (h / max_h)
                m = meta_cache.get(iid, {})
                nm = m.get("display_name", iid)
                cc = m.get("country_code", "?")
                scored.append((sc, r, h, nm, cc))
            scored.sort(reverse=True)
            results[slug] = {
                "method": f"60% OpenAlex 2016-2025 ({rec_obj['tier']}, n={rec_obj['total']}) + 40% OpenAlex 1950-2024",
                "top8": [
                    {"name": nm, "cc": cc, "cc_zh": CC_ZH.get(cc, cc), "score": round(sc, 3), "recent": r, "hist": h}
                    for sc, r, h, nm, cc in scored[:8]
                ],
            }

    out_path = RANK_CACHE_DIR / "quant_top8_all72.json"
    out_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Saved quantitative rankings for", len(results), "fields to", out_path)


if __name__ == "__main__":
    main()
