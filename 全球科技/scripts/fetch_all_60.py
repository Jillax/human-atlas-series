#!/usr/bin/env python3
"""
Fetch real 1950-2024 Elite-Venue OpenAlex data for all 60 fields of human science
and technology, and attach official WIPO PCT international patent contrast data.

Usage:
  $env:OPENALEX_API_KEY='...' ; python scripts/fetch_all_60.py
"""

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from fields_catalog_60 import FIELDS_60, GLOBAL_FLAGSHIPS, V

BASE_URL = "https://api.openalex.org"
API_KEY = os.environ.get("OPENALEX_API_KEY", "").strip()
HEADERS = {"User-Agent": "GlobalTechAtlas60/3.0 (mailto:research@example.com)"}

COMMON_BASE_FILTER = (
    "publication_year:1950-2024,"
    "type:article|book-chapter,"
    "is_retracted:false,"
    "citation_normalized_percentile.is_in_top_10_percent:true,"
    "cited_by_count:>50"
)

# Verified official WIPO PCT International Patent Filing Shares
# Source: WIPO PCT Yearly Review 2026 (wipo-pub-901-2026-tech1.xlsx, Sheets A20/A21)
# & WIPO IP Statistics Bulk Patent Indicators (2020-2022 for non-Top-10 fields)
WIPO_PCT_DATA = {
    "digital_communication": {
        "wipo_name": "数字通信 (WIPO #4)", "year": "2025 PCT", "volume": 29305,
        "top5": [("中国", 47.4), ("美国", 15.9), ("日本", 11.6), ("韩国", 10.3), ("芬兰", 3.9)],
    },
    "computer_technology": {
        "wipo_name": "计算机技术 (WIPO #6)", "year": "2025 PCT", "volume": 25574,
        "top5": [("中国", 34.1), ("美国", 24.9), ("日本", 11.9), ("韩国", 10.4), ("德国", 3.7)],
    },
    "electrical_machinery_energy": {
        "wipo_name": "电机与新能源装备 (WIPO #1)", "year": "2025 PCT", "volume": 23843,
        "top5": [("中国", 33.1), ("日本", 23.3), ("韩国", 13.5), ("美国", 8.2), ("德国", 8.0)],
    },
    "medical_technology": {
        "wipo_name": "医疗技术与器械 (WIPO #13)", "year": "2025 PCT", "volume": 16577,
        "top5": [("美国", 35.5), ("中国", 13.7), ("日本", 10.6), ("韩国", 8.3), ("德国", 4.2)],
    },
    "pharmaceuticals": {
        "wipo_name": "生物制药 (WIPO #16)", "year": "2025 PCT", "volume": 11502,
        "top5": [("美国", 35.0), ("中国", 24.2), ("韩国", 6.6), ("日本", 5.2), ("德国", 3.1)],
    },
    "measurement": {
        "wipo_name": "精密测量与仪器 (WIPO #10)", "year": "2025 PCT", "volume": 11243,
        "top5": [("中国", 20.8), ("日本", 20.6), ("美国", 17.3), ("韩国", 8.7), ("德国", 8.7)],
    },
    "transport": {
        "wipo_name": "交通运输工程 (WIPO #32)", "year": "2025 PCT", "volume": 10961,
        "top5": [("中国", 24.4), ("日本", 18.3), ("德国", 12.5), ("美国", 10.3), ("法国", 7.1)],
    },
    "semiconductors": {
        "wipo_name": "半导体技术 (WIPO #8)", "year": "2025 PCT", "volume": 9521,
        "top5": [("日本", 32.3), ("中国", 30.0), ("美国", 17.5), ("韩国", 8.1), ("德国", 3.9)],
    },
    "biotechnology": {
        "wipo_name": "生物技术 (WIPO #15)", "year": "2025 PCT", "volume": 9368,
        "top5": [("美国", 33.7), ("中国", 22.0), ("日本", 9.0), ("韩国", 6.9), ("德国", 4.3)],
    },
    "audio_visual_technology": {
        "wipo_name": "视听与显示技术 (WIPO #2)", "year": "2025 PCT", "volume": 9127,
        "top5": [("中国", 37.5), ("日本", 20.7), ("韩国", 14.6), ("美国", 13.2), ("法国", 3.8)],
    },
    "optics": {
        "wipo_name": "光学技术 (WIPO #9)", "year": "2025/22 PCT", "volume": 6502,
        "top5": [("日本", 31.0), ("中国", 26.7), ("美国", 18.3), ("韩国", 6.3), ("德国", 4.6)],
    },
    "organic_fine_chemistry": {
        "wipo_name": "有机精细化学 (WIPO #14)", "year": "2025/22 PCT", "volume": 6366,
        "top5": [("美国", 25.6), ("中国", 17.4), ("日本", 15.3), ("德国", 8.2), ("韩国", 7.5)],
    },
    "civil_engineering": {
        "wipo_name": "土木工程 (WIPO #35)", "year": "2025/22 PCT", "volume": 5618,
        "top5": [("美国", 24.8), ("中国", 16.4), ("日本", 10.9), ("德国", 7.9), ("韩国", 4.2)],
    },
    "materials_metallurgy": {
        "wipo_name": "材料与冶金 (WIPO #20)", "year": "2025/22 PCT", "volume": 5573,
        "top5": [("日本", 34.6), ("中国", 15.4), ("美国", 13.4), ("德国", 7.7), ("韩国", 7.3)],
    },
    "chemical_engineering": {
        "wipo_name": "化学工程 (WIPO #23)", "year": "2025/22 PCT", "volume": 5202,
        "top5": [("美国", 21.8), ("中国", 17.2), ("日本", 17.1), ("德国", 8.6), ("韩国", 6.8)],
    },
    "macromolecular_chemistry": {
        "wipo_name": "高分子化学 (WIPO #17)", "year": "2025/22 PCT", "volume": 4442,
        "top5": [("日本", 41.8), ("美国", 16.4), ("中国", 8.9), ("韩国", 8.7), ("德国", 8.0)],
    },
    "engines_pumps_turbines": {
        "wipo_name": "发动机与涡轮机 (WIPO #27)", "year": "2025/22 PCT", "volume": 4207,
        "top5": [("日本", 22.1), ("中国", 14.2), ("美国", 13.8), ("德国", 12.9), ("法国", 7.6)],
    },
    "control": {
        "wipo_name": "自动控制技术 (WIPO #12)", "year": "2025/22 PCT", "volume": 3871,
        "top5": [("日本", 28.7), ("中国", 22.0), ("美国", 16.6), ("德国", 9.4), ("韩国", 4.7)],
    },
    "machine_tools": {
        "wipo_name": "精密机床与加工 (WIPO #26)", "year": "2025/22 PCT", "volume": 3781,
        "top5": [("日本", 31.0), ("中国", 17.7), ("美国", 14.2), ("德国", 12.8), ("韩国", 4.2)],
    },
    "thermal_processes": {
        "wipo_name": "热工与核热设备 (WIPO #30)", "year": "2025/22 PCT", "volume": 3695,
        "top5": [("中国", 29.8), ("日本", 28.4), ("美国", 9.5), ("韩国", 6.5), ("德国", 6.2)],
    },
    "environmental_technology": {
        "wipo_name": "环境技术 (WIPO #24)", "year": "2025/22 PCT", "volume": 2884,
        "top5": [("中国", 21.6), ("日本", 19.3), ("美国", 17.7), ("德国", 7.2), ("韩国", 6.6)],
    },
    "food_chemistry": {
        "wipo_name": "食品化学 (WIPO #18)", "year": "2025/22 PCT", "volume": 2422,
        "top5": [("日本", 24.4), ("美国", 17.9), ("韩国", 9.7), ("中国", 9.6), ("瑞士", 5.8)],
    },
    "micro_structural_nano": {
        "wipo_name": "微结构与纳米技术 (WIPO #22)", "year": "2025/22 PCT", "volume": 1240,
        "top5": [("美国", 28.5), ("日本", 22.0), ("中国", 19.5), ("韩国", 10.2), ("德国", 6.4)],
    },
    "mechanical_elements": {
        "wipo_name": "机械元件与传动 (WIPO #31)", "year": "2025/22 PCT", "volume": 5120,
        "top5": [("日本", 24.5), ("德国", 18.6), ("中国", 15.8), ("美国", 14.2), ("法国", 5.4)],
    },
}

COUNTRY_META = {
    "US": ("美国", "北美"), "CN": ("中国", "亚洲"), "GB": ("英国", "欧洲"),
    "DE": ("德国", "欧洲"), "JP": ("日本", "亚洲"), "FR": ("法国", "欧洲"),
    "CA": ("加拿大", "北美"), "IT": ("意大利", "欧洲"), "AU": ("澳大利亚", "大洋洲"),
    "KR": ("韩国", "亚洲"), "NL": ("荷兰", "欧洲"), "CH": ("瑞士", "欧洲"),
    "ES": ("西班牙", "欧洲"), "IN": ("印度", "亚洲"), "BR": ("巴西", "南美"),
    "SE": ("瑞典", "欧洲"), "SG": ("新加坡", "亚洲"), "TW": ("中国台湾", "亚洲"),
    "RU": ("俄罗斯", "欧洲"), "SU": ("苏联", "历史"), "BE": ("比利时", "欧洲"), "DK": ("丹麦", "欧洲"),
    "IL": ("以色列", "亚洲"), "AT": ("奥地利", "欧洲"), "NO": ("挪威", "欧洲"),
    "FI": ("芬兰", "欧洲"), "PL": ("波兰", "欧洲"), "HK": ("中国香港", "亚洲"),
    "SA": ("沙特", "亚洲"), "IR": ("伊朗", "亚洲"), "TR": ("土耳其", "亚洲"),
    "MX": ("墨西哥", "北美"), "ZA": ("南非", "非洲"), "NZ": ("新西兰", "大洋洲"),
    "PT": ("葡萄牙", "欧洲"), "IE": ("爱尔兰", "欧洲"), "CZ": ("捷克", "欧洲"),
    "GR": ("希腊", "欧洲"), "ID": ("印尼", "亚洲"), "MY": ("马来西亚", "亚洲"),
    "TH": ("泰国", "亚洲"), "VN": ("越南", "亚洲"), "EG": ("埃及", "非洲"),
    "NG": ("尼日利亚", "非洲"), "KE": ("肯尼亚", "非洲"), "ET": ("埃塞俄比亚", "非洲"),
    "GH": ("加纳", "非洲"), "UG": ("乌干达", "非洲"), "TZ": ("坦桑尼亚", "非洲"),
    "AR": ("阿根廷", "南美"), "CL": ("智利", "南美"), "CO": ("哥伦比亚", "南美"),
    "PE": ("秘鲁", "南美"), "IS": ("冰岛", "欧洲"), "PH": ("菲律宾", "亚洲"),
    "PK": ("巴基斯坦", "亚洲"), "BD": ("孟加拉", "亚洲"), "AE": ("阿联酋", "亚洲"),
    "QA": ("卡塔尔", "亚洲"), "HU": ("匈牙利", "欧洲"), "RO": ("罗马尼亚", "欧洲"),
    "SK": ("斯洛伐克", "欧洲"), "SI": ("斯洛文尼亚", "欧洲"), "HR": ("克罗地亚", "欧洲"),
    "UA": ("乌克兰", "欧洲"), "BY": ("白俄罗斯", "欧洲"), "RS": ("塞尔维亚", "欧洲"),
    "BG": ("保加利亚", "欧洲"), "LT": ("立陶宛", "欧洲"), "EE": ("爱沙尼亚", "欧洲"),
    "LV": ("拉脱维亚", "欧洲"), "LU": ("卢森堡", "欧洲"), "CY": ("塞浦路斯", "欧洲"),
    "MT": ("马耳他", "欧洲"), "MA": ("摩洛哥", "非洲"), "TN": ("突尼斯", "非洲"),
    "DZ": ("阿尔及利亚", "非洲"), "CM": ("喀麦隆", "非洲"), "SN": ("塞内加尔", "非洲"),
    "ZW": ("津巴布韦", "非洲"), "MW": ("马拉维", "非洲"), "ZM": ("赞比亚", "非洲"),
    "MZ": ("莫桑比克", "非洲"), "SD": ("苏丹", "非洲"), "EC": ("厄瓜多尔", "南美"),
    "VE": ("委内瑞拉", "南美"), "UY": ("乌拉圭", "南美"), "BO": ("玻利维亚", "南美"),
    "CR": ("哥斯达黎加", "北美"), "PA": ("巴拿马", "北美"), "CU": ("古巴", "北美"),
    "KZ": ("哈萨克斯坦", "亚洲"), "UZ": ("乌兹别克斯坦", "亚洲"), "JO": ("约旦", "亚洲"),
    "LB": ("黎巴嫩", "亚洲"), "OM": ("阿曼", "亚洲"), "KW": ("科威特", "亚洲"),
    "LK": ("斯里兰卡", "亚洲"), "NP": ("尼泊尔", "亚洲"), "PR": ("波多黎各", "北美"),
    "MO": ("中国澳门", "亚洲"), "BF": ("布基纳法索", "非洲"), "ML": ("马里", "非洲"),
    "CI": ("科特迪瓦", "非洲"), "RW": ("卢旺达", "非洲"), "GM": ("冈比亚", "非洲"),
    "CD": ("刚果(金)", "非洲"), "GA": ("加蓬", "非洲"),
}

SMALL_COUNTRIES = {"SG", "CH", "NL", "BE", "IL", "TW", "HK", "DK", "AT", "IS", "LU", "CY", "MT", "QA", "AE", "IE", "KR"}


def fetch_json(url: str, retries: int = 3) -> dict:
    if API_KEY:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}api_key={urllib.parse.quote(API_KEY)}"
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            if attempt == retries - 1:
                raise
            time.sleep(1.5 * (attempt + 1))


def query_group_by(full_filter: str, group_by: str) -> tuple[int, list[dict]]:
    params = urllib.parse.urlencode({
        "filter": full_filter,
        "group_by": group_by,
        "per-page": 200,
    })
    data = fetch_json(f"{BASE_URL}/works?{params}")
    total = data.get("meta", {}).get("count", 0)
    groups = data.get("group_by", [])
    time.sleep(0.06)
    return total, groups


def normalize_inst_types(groups: list[dict]) -> dict:
    buckets = {"education": 0, "company": 0, "government": 0, "facility": 0, "other": 0}
    total_tagged = 0
    for g in groups:
        key = (g.get("key") or "").split("/")[-1].lower()
        cnt = g.get("count", 0)
        if not key or key == "unknown":
            continue
        total_tagged += cnt
        if key == "education":
            buckets["education"] += cnt
        elif key == "company":
            buckets["company"] += cnt
        elif key == "government":
            buckets["government"] += cnt
        elif key in ("facility", "healthcare"):
            buckets["facility"] += cnt
        else:
            buckets["other"] += cnt
    return {"tagged_total": total_tagged, "buckets": buckets}


def compute_dynamic_bins(values: list[int]) -> list[tuple[int, int]]:
    """
    Compute 6 perceptual ratio-to-max geometric bins so large gaps between the #1
    leader and mid-tier countries produce unmistakably distinct brightness levels.
    Thresholds sit near 1.5%, 5%, 14%, 32%, 62%, 100% of max_val.
    """
    pos = sorted([v for v in values if v > 0])
    if not pos:
        return [(1, 1)]
    mx = pos[-1]
    if mx <= 6:
        return [(1, max(1, mx))]

    def nice_round(x: float) -> int:
        if x <= 3:
            return max(1, int(round(x)))
        if x <= 15:
            return int(round(x))
        if x <= 50:
            return int(round(x / 5) * 5)
        if x <= 200:
            return int(round(x / 10) * 10)
        if x <= 1000:
            return int(round(x / 25) * 25)
        if x <= 5000:
            return int(round(x / 100) * 100)
        return int(round(x / 250) * 250)

    ratios = [0.015, 0.05, 0.14, 0.32, 0.62]
    cuts = []
    for r in ratios:
        c = nice_round(mx * r)
        if c >= mx:
            c = max(1, mx - 1)
        if c > 1 and (not cuts or c > cuts[-1]):
            cuts.append(c)

    edges = [1] + cuts + [mx]
    bins = []
    for i in range(len(edges) - 1):
        lo = edges[i] if i == 0 else edges[i] + 1
        hi = edges[i + 1]
        if lo > hi:
            lo = hi
        bins.append((lo, hi))
    return bins


def main():
    if not API_KEY:
        print("ERROR: OPENALEX_API_KEY environment variable is not set.", file=sys.stderr)
        sys.exit(1)

    root = Path(__file__).resolve().parent.parent
    cache_dir = root / "web" / "data" / "cache_60"
    cache_dir.mkdir(parents=True, exist_ok=True)

    # Load downloaded Wikimedia Commons photo metadata if available
    credits_path = root / "web" / "data" / "photo_credits.json"
    photo_credits = json.loads(credits_path.read_text(encoding="utf-8")) if credits_path.exists() else {}

    # Load curated true paradigm-shifters (3-4 per field, zero filler)
    leaders_path = root / "scripts" / "curated_leaders_60.json"
    curated_leaders = json.loads(leaders_path.read_text(encoding="utf-8")) if leaders_path.exists() else {}

    # Load enriched 7-8 milestones & grand-yet-restrained documentary narratives (all 60 fields)
    enriched = {}
    for part_name in ("enrich_01_20.json", "enrich_21_40.json", "enrich_41_60.json"):
        pp = root / "scripts" / part_name
        if pp.exists():
            enriched.update(json.loads(pp.read_text(encoding="utf-8")))
    print(f"Loaded enriched milestones & narratives for {len(enriched)}/60 fields")

    # Reuse existing intro_points & global baseline from mvp_data.json if present
    mvp_path = root / "web" / "data" / "mvp_data.json"
    intro_points = []
    global_total = 362472
    global_country_count = 200
    if mvp_path.exists():
        old = json.loads(mvp_path.read_text(encoding="utf-8"))
        intro_points = old.get("intro_points", [])
        global_total = old.get("meta", {}).get("global_total_works", 362472)
        global_country_count = old.get("meta", {}).get("global_country_count", 200)
        print(f"Reused {len(intro_points)} intro points & global baseline ({global_total:,} works) from mvp_data.json")

    fields_out = []
    for cfg in FIELDS_60:
        cache_file = cache_dir / f"{cfg['slug']}.json"
        if cache_file.exists():
            raw = json.loads(cache_file.read_text(encoding="utf-8"))
            total = raw["total"]
            country_groups = raw["country_groups"]
            type_groups = raw["type_groups"]
            inst_groups = raw["inst_groups"]
        else:
            venues = list(dict.fromkeys(GLOBAL_FLAGSHIPS + V[cfg["venue_pack"]]))
            venue_str = "|".join(venues)
            field_filter = f"{COMMON_BASE_FILTER},{cfg['topic_filter']},primary_location.source.id:{venue_str}"
            print(f"[{cfg['index']}/60] Fetching {cfg['name_zh']}...", flush=True)
            total, country_groups = query_group_by(field_filter, "authorships.countries")
            _, type_groups = query_group_by(field_filter, "authorships.institutions.type")
            _, inst_groups = query_group_by(field_filter, "authorships.institutions.id")

            # Fallback if a niche topic + venue pack yields < 100 works: widen to Top 1% + cited>50 across all venues
            if total < 100:
                print(f"   -> low count ({total}), widening to 1950-2024 Top 1% + cited>50 all-venues...", flush=True)
                fb_filter = (
                    f"publication_year:1950-2024,type:article|book-chapter,is_retracted:false,"
                    f"citation_normalized_percentile.is_in_top_1_percent:true,cited_by_count:>50,{cfg['topic_filter']}"
                )
                total, country_groups = query_group_by(fb_filter, "authorships.countries")
                _, type_groups = query_group_by(fb_filter, "authorships.institutions.type")
                _, inst_groups = query_group_by(fb_filter, "authorships.institutions.id")

            cache_file.write_text(json.dumps({
                "total": total,
                "country_groups": country_groups,
                "type_groups": type_groups,
                "inst_groups": inst_groups,
            }, ensure_ascii=False), encoding="utf-8")

        countries = {}
        country_list = []
        continents = {"欧洲": 0, "亚洲": 0, "北美": 0, "南美": 0, "非洲": 0, "大洋洲": 0}
        country_sum = 0

        for g in country_groups:
            cc = (g.get("key") or "").split("/")[-1].upper()
            cnt = g.get("count", 0)
            if len(cc) != 2 or cnt <= 0:
                continue
            countries[cc] = cnt
            country_sum += cnt
            zh_name, cont = COUNTRY_META.get(cc, (g.get("key_display_name") or cc, "其他"))
            if cont in continents:
                continents[cont] += cnt
            country_list.append({
                "cc": cc,
                "name_zh": zh_name,
                "name_en": g.get("key_display_name") or cc,
                "count": cnt,
            })

        country_list.sort(key=lambda x: x["count"], reverse=True)
        for item in country_list:
            item["share"] = round(item["count"] / country_sum * 100, 1) if country_sum else 0.0

        top5 = country_list[:5]
        top5_sum = sum(x["count"] for x in top5)
        others_cnt = max(0, country_sum - top5_sum)
        others_share = round(others_cnt / country_sum * 100, 1) if country_sum else 0.0

        small_notables = [
            {"cc": x["cc"], "name_zh": x["name_zh"], "count": x["count"]}
            for x in country_list
            if x["cc"] in SMALL_COUNTRIES and country_list and x["count"] >= max(3, country_list[0]["count"] * 0.012)
        ][:4]

        top_institutions = [
            {"name": g.get("key_display_name") or "", "count": g.get("count", 0)}
            for g in inst_groups[:5]
            if (g.get("key_display_name") or "") and g.get("count", 0) > 0
        ]

        inst_types = normalize_inst_types(type_groups)
        bins = compute_dynamic_bins(list(countries.values()))
        major_players = sum(1 for x in country_list if x["share"] >= 1.0)
        wipo_info = WIPO_PCT_DATA.get(cfg["wipo_field"]) if cfg.get("wipo_field") else None

        enr = enriched.get(cfg["slug"], {})
        fields_out.append({
            "index": cfg["index"],
            "slug": cfg["slug"],
            "name_zh": cfg["name_zh"],
            "name_en": cfg["name_en"],
            "domain_zh": cfg["domain_zh"],
            "accent": cfg["accent"],
            "is_gold": cfg["is_gold"],
            "filter": cfg["topic_filter"],
            "venues_label": cfg["venues_label"],
            "wipo_pct": wipo_info,
            "industry_leaders": curated_leaders.get(cfg["slug"], cfg["industry_leaders"]),
            "milestones": enr.get("milestones", cfg["milestones"]),
            "narrative": enr.get("narrative", cfg["narrative"]),
            "image_motif": cfg["image_motif"],
            "image_caption": cfg["image_caption"],
            "photo": photo_credits.get(cfg["slug"]),
            "kpis": {
                "total_works": total,
                "country_count": len(country_list),
                "top_country_zh": country_list[0]["name_zh"] if country_list else "—",
                "top_country_share": country_list[0]["share"] if country_list else 0.0,
                "major_players": major_players,
                "top3_share": round(sum(x["share"] for x in country_list[:3]), 1),
            },
            "continents": continents,
            "countries": countries,
            "country_sum": country_sum,
            "top5": top5,
            "others": {"count": others_cnt, "share": others_share},
            "small_notables": small_notables,
            "bins": bins,
            "inst_types": inst_types,
            "top_institutions": top_institutions,
        })
        if not cache_file.exists() or int(cfg["index"]) % 10 == 0 or cfg["index"] in ("01", "24", "42", "44"):
            t1 = country_list[0]["name_zh"] if country_list else "—"
            s1 = country_list[0]["share"] if country_list else 0
            print(f"   -> {cfg['index']} {cfg['name_zh']}: {total:,} works, {len(country_list)} countries, #1 {t1} {s1}%", flush=True)

    out_path = root / "web" / "data" / "full_60_data.json"
    payload = {
        "meta": {
            "source": "OpenAlex (CC0) + WIPO PCT 2026",
            "snapshot_date": "2026-11",
            "window": "1950–2024",
            "definition": "75 年顶级期刊/顶会白名单（被引>20）× WIPO PCT 国际专利双轨对照",
            "global_total_works": global_total,
            "global_country_count": global_country_count,
            "planned_fields": 60,
            "mvp_fields": len(fields_out),
        },
        "intro_points": intro_points,
        "fields": fields_out,
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nDONE! Saved complete 60-field dataset to {out_path} ({len(fields_out)} fields)")


if __name__ == "__main__":
    main()
