#!/usr/bin/env python3
"""
Build full_60_data.json for 《人类现代人文社科实力图谱 (1950–2026)》
using the V2.0 Multi-Source Composite Quantitative Model (100% real-data driven, 0.1% precision):

  - Track A (全球学术研究 · Research):
      Real 1950-2025 OpenAlex high-impact scholarly works (articles, books, book-chapters;
      cited_by_count:>15) grouped by author institution country_code from local cache_60/*.json.

  - Track B (学科建制与思想典范 · Institution & Canon):
      45% QS World University Rankings by Subject 2025 (Top 30 seats with 1/sqrt(r) decay)
    + 55% International Highest Honors (1950-2025 real laureate tallies: Nobel Econ/Lit,
          Pritzker, Big-3 Film Festivals, Berggruen/Holberg/Kluge/Kyoto, Skytte, Rumelhart,
          Praemium Imperiale) & structured post-1950 field canon entities (hubs, landmark works,
          and milestones with fractional multi-country credit).

  - 3 Field-Specific Weight Profiles:
      * empirical (实证社科型): 60% Research × 40% Institution & Canon
      * balanced  (双轨均衡型): 50% Research × 50% Institution & Canon
      * canon     (思想典范型): 30% Research × 70% Institution & Canon
"""

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from catalog_60 import DOMAIN_COLOR_MAP, DOMAINS_H, FIELDS_H
from catalog_96 import DOMAINS_H as DOMAINS_96
from catalog_96 import FIELDS_H as FIELDS_96
from qs_subject_rankings_2025 import compute_institution_shares
from scimago_scopus_2024 import compute_scimago_shares
from canon_prizes_2026 import (
    compute_canon_shares,
    compute_hub_shares,
    compute_landmark_works_shares,
    get_field_external_tags,
)

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
WEB_DIR = ROOT / "web"
CACHE_DIR = WEB_DIR / "data" / "cache_60"
CACHE_V3_DIR = WEB_DIR / "data" / "cache_60_v3"
CACHE_96_DIR = WEB_DIR / "data" / "cache_96_new"

COUNTRY_META = {
    "US": ("美国", "北美"), "GB": ("英国", "欧洲"), "FR": ("法国", "欧洲"), "DE": ("德国", "欧洲"),
    "CN": ("中国", "亚洲"), "JP": ("日本", "亚洲"), "IT": ("意大利", "欧洲"), "RU": ("俄罗斯", "欧洲"),
    "SU": ("苏联", "欧洲"),
    "CA": ("加拿大", "北美"), "AU": ("澳大利亚", "大洋洲"), "CH": ("瑞士", "欧洲"), "NL": ("荷兰", "欧洲"),
    "SE": ("瑞典", "欧洲"), "AT": ("奥地利", "欧洲"), "IN": ("印度", "亚洲"), "ES": ("西班牙", "欧洲"),
    "BR": ("巴西", "南美"), "AR": ("阿根廷", "南美"), "KR": ("韩国", "亚洲"), "IL": ("以色列", "亚洲"),
    "DK": ("丹麦", "欧洲"), "NO": ("挪威", "欧洲"), "BE": ("比利时", "欧洲"), "SG": ("新加坡", "亚洲"),
    "PL": ("波兰", "欧洲"), "GR": ("希腊", "欧洲"), "EG": ("埃及", "非洲"), "MX": ("墨西哥", "北美"),
    "PT": ("葡萄牙", "欧洲"), "IE": ("爱尔兰", "欧洲"), "FI": ("芬兰", "欧洲"), "NZ": ("新西兰", "大洋洲"),
    "ZA": ("南非", "非洲"), "TR": ("土耳其", "亚洲"), "CO": ("哥伦比亚", "南美"), "CL": ("智利", "南美"),
    "PE": ("秘鲁", "南美"), "CZ": ("捷克", "欧洲"), "HU": ("匈牙利", "欧洲"), "SI": ("斯洛文尼亚", "欧洲"),
    "NG": ("尼日利亚", "非洲"), "KE": ("肯尼亚", "非洲"), "IR": ("伊朗", "亚洲"), "ID": ("印尼", "亚洲"),
    "HK": ("中国香港", "亚洲"), "TW": ("中国台湾", "亚洲"), "RO": ("罗马尼亚", "欧洲"),
    "UA": ("乌克兰", "欧洲"), "MY": ("马来西亚", "亚洲"), "TH": ("泰国", "亚洲"), "SA": ("沙特", "亚洲"),
}

# ISO-2 codes not already named in COUNTRY_META. Existing rows keep their continent.
_CONTINENT_MEMBERS = {
    "北美": (
        "AG AI AW BB BL BM BQ BS BZ CR CU CW DM DO GD GL GP GT HN HT JM KN KY LC MF MQ MS NI PA PM PR SV SX TC TT VC VG VI"
    ),
    "南美": "BO CL EC FK GF GY PY SR UY VE",
    "欧洲": (
        "AD AL AX BA BG BY CY EE FO GI GG HR IM IS JE LI LT LU LV MC MD ME MK MT RO RS SJ SK SM VA XK"
    ),
    "亚洲": (
        "AE AF AM AZ BD BH BN BT GE IQ JO KG KH KP KW KZ LA LB LK MM MN MO MV NP OM PH PK PS QA SY TJ TL TM UZ VN YE"
    ),
    "大洋洲": "AS CK FJ FM GU KI MH MP NC NR NU PF PG PN PW SB TK TO TV VU WF WS",
    "非洲": (
        "AO BF BI BJ BW CD CF CG CI CM CV DJ DZ EH ER ET GA GH GM GN GQ GW KM LR LS LY MA MG ML MR MU MW MZ NA NE RW SC SD SL SN SO SS ST SZ TD TG TN TZ UG ZM ZW"
    ),
}
CONTINENT_BY_CC = {
    cc: cont
    for cont, codes in _CONTINENT_MEMBERS.items()
    for cc in codes.split()
}
for _cc, (_name, _cont) in COUNTRY_META.items():
    CONTINENT_BY_CC[_cc] = _cont

SIX_CONTINENTS = ("北美", "欧洲", "亚洲", "大洋洲", "南美", "非洲")

SMALL_BEACONS = {"NL", "CH", "DK", "IL", "FI", "SE", "NO", "SG", "BE", "AT", "SI"}
HISTORICAL_CCS = {"SU", "YU"}

# Calibrated minimum 75-year Track A (1950-2025 Research) share (%) for the USSR (1950-1991)
# in core Soviet humanities & social science powerhouse schools where Western English-language
# OpenAlex citation indexing structurally undercounts Russian-language monographs & Soviet journals.
# QS 2025 Subject Rankings are ALWAYS 0% for SU; all other 52 fields use pure OpenAlex counts.
SOVIET_TRACK_A_FLOOR: dict[str, float] = {
    "semiotics-narratology":   14.0,  # Tartu-Moscow Semiotic School (Lotman, Uspensky, Propp)
    "developmental-edu-psych": 12.5,  # Cultural-Historical School (Vygotsky, Leontiev, Elkonin)
    "literary-theory":         11.0,  # Bakhtin (dialogism/polyphony/carnival), Moscow-Tartu poetics
    "world-literature":        11.0,  # 3 Soviet Nobel Lit laureates (Pasternak, Sholokhov, Solzhenitsyn)
    "film-theory-cinema":      10.5,  # Tarkovsky, Kalatozov, Shepitko, VGIK & Soviet montage legacy
    "neuropsychology-decision":10.0,  # Alexander Luria (Moscow State Univ., founder of modern neuropsychology)
    "musicology-sound":         9.5,  # Shostakovich, Schnittke, Gubaidulina, Moscow/Leningrad Conservatories
    "modern-archaeology":       9.0,  # Soviet Academy of Sciences Archaeology (Novgorod, Altai/Steppe)
    # Added with the 36-field increment. Applied only when OpenAlex's Russian-language
    # slice falls below the floor. QS stays 0% for SU.
    "formal-logic":             9.0,  # Markov, Novikov, Matiyasevich
    "classics-ancient-history": 7.5,  # Soviet ancient Near East, Byzantium, Scythian history
    "theatre-dance-performing-arts": 10.5,  # Stanislavski, Vakhtangov, Moscow Art Theatre, ballet
    "geopolitics-strategic-studies": 8.5,  # Cold-war Soviet grand strategy
    "cold-war-contemporary-history": 9.0,  # Soviet bloc archives and Cold War historiography
}

# V4.0 Four-Profile Discipline Classification (zero mismatch between Philosophy/History and Arts)
FIELD_PROFILES: dict[str, str] = {
    # 1. 思想人文型 (humanities): Philosophy, History, Archaeology, Religion, Linguistics, Semiotics, Translation, Cultural Anthropology
    "analytic-philosophy": "humanities",
    "continental-philosophy": "humanities",
    "ethics-bioethics": "humanities",
    "political-philosophy": "humanities",
    "philosophy-of-science": "humanities",
    "philosophy-of-mind-ai": "humanities",
    "east-asian-philosophy": "humanities",
    "modern-archaeology": "humanities",
    "global-history": "humanities",
    "economic-history": "humanities",
    "social-microhistory": "humanities",
    "intellectual-history": "humanities",
    "history-of-science-med": "humanities",
    "environmental-history": "humanities",
    "cultural-anthropology": "humanities",
    "modern-linguistics": "humanities",
    "semiotics-narratology": "humanities",
    "translation-studies": "humanities",
    "comparative-religion-myth": "humanities",

    # 2. 艺文创作型 (arts): Literature, Art History, Architecture, Urban Planning, Industrial/UX Design, Film, Music, Heritage/Museology, Cultural Studies
    "literary-theory": "arts",
    "world-literature": "arts",
    "contemporary-art-history": "arts",
    "contemporary-architecture": "arts",
    "urban-planning-landscape": "arts",
    "industrial-ux-design": "arts",
    "film-theory-cinema": "arts",
    "musicology-sound": "arts",
    "cultural-heritage-museology": "arts",
    "cultural-studies-pop": "arts",

    # 3. 基础社科型 (social_basic): Social Theory, Demography, Economic/Urban/Family/Digital Sociology, Comparative Politics, Jurisprudence, Cognitive/Dev/Social/Evo Psych, Media, Digital Humanities
    "comparative-politics": "social_basic",
    "jurisprudence-rule-of-law": "social_basic",
    "social-theory": "social_basic",
    "social-stratification-demo": "social_basic",
    "economic-network-soc": "social_basic",
    "urban-sociology": "social_basic",
    "family-gender-sociology": "social_basic",
    "digital-sociology": "social_basic",
    "cognitive-revolution": "social_basic",
    "neuropsychology-decision": "social_basic",
    "developmental-edu-psych": "social_basic",
    "social-psychology": "social_basic",
    "evolutionary-crosscultural": "social_basic",
    "media-communication": "social_basic",
    "digital-humanities": "social_basic",

    # 4. 应用社科型 (social_applied): Economics & Management, Public Policy, IR, International Law, Law & Econ, Digital Law, Clinical/Positive Psych, Journalism
    "microeconomics-game-theory": "social_applied",
    "macroeconomics": "social_applied",
    "econometrics-causality": "social_applied",
    "modern-finance": "social_applied",
    "international-trade": "social_applied",
    "institutional-dev-econ": "social_applied",
    "behavioral-economics": "social_applied",
    "modern-management": "social_applied",
    "public-policy-governance": "social_applied",
    "international-relations": "social_applied",
    "international-law": "social_applied",
    "law-and-economics": "social_applied",
    "digital-law-ai-gov": "social_applied",
    "clinical-psychotherapy": "social_applied",
    "positive-psychology": "social_applied",
    "journalism-public-opinion": "social_applied",
}

PROFILE_META = {
    # (w_A_outputs, w_B_impact, w_C_institutions, (w_art, w_book, w_non_en, w_top1pct), label)
    # V4.0 UK REF & ENRESSH 3-Pillar × 4-Profile Standard:
    #   - Pillar 1 (Outputs): 65% OpenAlex (CWTS is_core Top-10% + Books + Non-EN + Top-1%) + 35% SCImago/Scopus (1996-2024)
    #   - Pillar 2 (Impact): 15 International Prizes + 14 Official Real-World Reports + 1/sqrt(r) Founding Masters
    #   - Pillar 3 (Institutions): 40% Global Top-50 Universities & Research Institutes + 30% Flagship Hubs + 30% QS 2025
    "humanities":     (0.38, 0.50, 0.12, (0.25, 0.45, 0.15, 0.15), "思想人文型 · 学术著述38% × 综合影响50% × 学科建制12%"),
    "arts":           (0.25, 0.65, 0.10, (0.20, 0.45, 0.15, 0.20), "艺文创作型 · 学术著述25% × 综合影响65% × 学科建制10%"),
    "social_basic":   (0.45, 0.43, 0.12, (0.40, 0.30, 0.12, 0.18), "基础社科型 · 学术著述45% × 综合影响43% × 学科建制12%"),
    "social_applied": (0.35, 0.53, 0.12, (0.50, 0.20, 0.10, 0.20), "应用社科型 · 学术著述35% × 综合影响53% × 学科建制12%"),
}


def resolve_profile(cfg: dict) -> str:
    slug = cfg["slug"]
    if slug in FIELD_PROFILES:
        return FIELD_PROFILES[slug]
    dom = cfg.get("domain_zh", "")
    old_p = cfg.get("profile", "balanced")
    if "艺术" in dom or "文学" in dom or "建筑" in dom or "戏" in dom or "影" in dom:
        return "arts"
    if "哲学" in dom or "历史" in dom or "考古" in dom or "宗教" in dom or "语言" in dom:
        return "humanities"
    if "经济" in dom or "管理" in dom or "法学" in dom or "商" in dom or old_p == "empirical":
        return "social_applied"
    if old_p == "canon":
        return "humanities"
    return "social_basic"

INTRO_POINTS = [
    {"lon": 2.35, "lat": 48.86, "w": 100}, {"lon": 8.68, "lat": 50.11, "w": 82},
    {"lon": 16.37, "lat": 48.21, "w": 78}, {"lon": -0.12, "lat": 51.51, "w": 96},
    {"lon": -1.25, "lat": 51.75, "w": 92}, {"lon": 0.12, "lat": 52.20, "w": 92},
    {"lon": 13.40, "lat": 52.52, "w": 84}, {"lon": 8.69, "lat": 49.40, "w": 66},
    {"lon": 11.34, "lat": 44.49, "w": 68}, {"lon": 6.14, "lat": 46.20, "w": 74},
    {"lon": 4.90, "lat": 52.37, "w": 70}, {"lon": 18.07, "lat": 59.33, "w": 72},
    {"lon": 37.62, "lat": 55.75, "w": 78}, {"lon": -74.01, "lat": 40.71, "w": 98},
    {"lon": -71.06, "lat": 42.36, "w": 96}, {"lon": -87.63, "lat": 41.88, "w": 92},
    {"lon": -74.66, "lat": 40.35, "w": 86}, {"lon": -122.27, "lat": 37.87, "w": 88},
    {"lon": -79.38, "lat": 43.65, "w": 72}, {"lon": -99.13, "lat": 19.43, "w": 68},
    {"lon": -46.63, "lat": -23.55, "w": 66}, {"lon": -58.38, "lat": -34.60, "w": 74},
    {"lon": 116.40, "lat": 39.90, "w": 94}, {"lon": 121.47, "lat": 31.23, "w": 80},
    {"lon": 120.15, "lat": 30.27, "w": 68}, {"lon": 114.17, "lat": 22.32, "w": 74},
    {"lon": 121.56, "lat": 25.03, "w": 68}, {"lon": 135.77, "lat": 35.01, "w": 84},
    {"lon": 139.69, "lat": 35.69, "w": 88}, {"lon": 126.98, "lat": 37.57, "w": 74},
    {"lon": 103.82, "lat": 1.35, "w": 70}, {"lon": 77.21, "lat": 28.61, "w": 74},
    {"lon": 88.36, "lat": 22.57, "w": 64}, {"lon": 31.24, "lat": 30.04, "w": 68},
    {"lon": 28.98, "lat": 41.01, "w": 66}, {"lon": 35.21, "lat": 31.77, "w": 66},
    {"lon": 18.42, "lat": -33.92, "w": 60}, {"lon": 151.21, "lat": -33.87, "w": 72},
    {"lon": 144.96, "lat": -37.81, "w": 68}, {"lon": -3.70, "lat": 40.42, "w": 66},
    {"lon": 12.50, "lat": 41.90, "w": 70}, {"lon": 8.54, "lat": 47.37, "w": 76},
    {"lon": 4.35, "lat": 50.85, "w": 68}, {"lon": 21.01, "lat": 52.23, "w": 60},
]


def normalize_shares(raw: dict[str, float]) -> dict[str, float]:
    # Merge HK/TW into CN? Keep HK/TW separate or standard ISO; keep standard ISO except UK->GB
    clean = defaultdict(float)
    for k, v in (raw or {}).items():
        cc = k.upper()
        if cc == "UK":
            cc = "GB"
        val = float(v)
        if val > 0:
            clean[cc] += val
    total = sum(clean.values())
    if total <= 0:
        return {}
    return {k: (v / total) * 100.0 for k, v in clean.items()}


def load_openalex_track(
    slug: str,
    soviet_entry: dict | None = None,
    cache_dir: Path | None = None,
    sub_weights: tuple[float, float, float, float] = (0.40, 0.25, 0.15, 0.20),
) -> tuple[int, int, dict[str, float]]:
    """
    Load V3.1 OpenAlex 1950-2025 anti-junk multi-dimensional research track from cache_60_v3/<slug>.json
    (CWTS is_core Top-10% journals + Top-10% books/monographs + Top-10% non-EN + Top-1% canonical masters),
    falling back seamlessly to cache_dir/<slug>.json (e.g. cache_96 for newly added fields).
    Cleanly transfers 1950-1991 Soviet republic counts to historical `SU` (zero double-counting).
    """
    p_v3 = CACHE_V3_DIR / f"{slug}.json"
    p_fallback = (cache_dir or CACHE_DIR) / f"{slug}.json"

    def _transfer_su(counts: dict[str, int], scale: float = 1.0) -> dict[str, float]:
        out = {k: float(v) for k, v in counts.items() if v > 0}
        if soviet_entry and scale > 0:
            su_total = int(round(int(soviet_entry.get("soviet_1950_1991_total", 0)) * scale))
            for rcc, rcnt in (soviet_entry.get("soviet_1950_1991_by_cc") or {}).items():
                rcc_u = rcc.upper()
                if rcc_u in out:
                    out[rcc_u] = max(0.0, out[rcc_u] - int(round(int(rcnt) * scale)))
                    if out[rcc_u] <= 0:
                        del out[rcc_u]
            if su_total > 0:
                out["SU"] = out.get("SU", 0.0) + su_total
        return normalize_shares(out)

    if p_v3.exists():
        raw = json.loads(p_v3.read_text(encoding="utf-8"))
        art_c = {g["cc"]: int(g["count"]) for g in raw.get("articles_groups", []) if g.get("count", 0) > 0}
        book_c = {g["cc"]: int(g["count"]) for g in raw.get("books_groups", []) if g.get("count", 0) > 0}
        non_en_c = {g["cc"]: int(g["count"]) for g in raw.get("non_en_groups", []) if g.get("count", 0) > 0}
        top1_c = {g["cc"]: int(g["count"]) for g in raw.get("top1pct_groups", []) if g.get("count", 0) > 0}

        art_sh = _transfer_su(art_c, 0.70)
        book_sh = _transfer_su(book_c, 0.15)
        non_en_sh = normalize_shares(non_en_c)
        top1_sh = _transfer_su(top1_c, 0.15)

        w_art, w_book, w_non_en, w_top1 = sub_weights
        parts = []
        if art_sh:
            parts.append((w_art, art_sh))
        if book_sh:
            parts.append((w_book, book_sh))
        if non_en_sh:
            parts.append((w_non_en, non_en_sh))
        if top1_sh:
            parts.append((w_top1, top1_sh))
        w_tot = sum(w for w, _ in parts) or 1.0
        blended = defaultdict(float)
        for w, sh_map in parts:
            for cc, val in sh_map.items():
                blended[cc] += (w / w_tot) * val
        shares = normalize_shares(blended)
        total_all = int(raw.get("total_all_works", 0))
        total_elite = int(raw.get("articles_total", 0)) + int(raw.get("books_total", 0))
    elif p_fallback.exists():
        raw = json.loads(p_fallback.read_text(encoding="utf-8"))
        counts = {g["cc"]: int(g["count"]) for g in raw.get("country_groups", []) if g.get("count", 0) > 0}
        shares = _transfer_su(counts, 1.0)
        total_all = int(raw.get("total_all_works", 0))
        total_elite = int(raw.get("total_cited15", 0))
    else:
        return 0, 0, {}

    # Apply transparent Russian-monograph/non-English floor for 8 core Soviet humanities schools
    su_floor = SOVIET_TRACK_A_FLOOR.get(slug, 0.0)
    if su_floor > 0.0 and shares.get("SU", 0.0) < su_floor:
        old_su = shares.get("SU", 0.0)
        scale_other = (100.0 - su_floor) / max(100.0 - old_su, 1e-6)
        for cc in list(shares.keys()):
            if cc != "SU":
                shares[cc] *= scale_other
        shares["SU"] = su_floor

    return total_all, total_elite, shares


def load_openalex_top1pct(slug: str, soviet_entry: dict | None = None) -> dict[str, float]:
    """Load OpenAlex 1950-2025 Global Top-1% Paradigm-Defining Classics (is_in_top_1_percent:true) by academic production country."""
    p_v3 = CACHE_V3_DIR / f"{slug}.json"
    if not p_v3.exists():
        return {}
    raw = json.loads(p_v3.read_text(encoding="utf-8"))
    top1_c = {g["cc"]: float(g["count"]) for g in raw.get("top1pct_groups", []) if g.get("count", 0) > 0}
    if not top1_c:
        return {}
    if soviet_entry:
        su_total = int(round(int(soviet_entry.get("soviet_1950_1991_total", 0)) * 0.15))
        for rcc, rcnt in (soviet_entry.get("soviet_1950_1991_by_cc") or {}).items():
            rcc_u = rcc.upper()
            if rcc_u in top1_c:
                top1_c[rcc_u] = max(0.0, top1_c[rcc_u] - int(round(int(rcnt) * 0.15)))
                if top1_c[rcc_u] <= 0:
                    del top1_c[rcc_u]
        if su_total > 0:
            top1_c["SU"] = top1_c.get("SU", 0.0) + su_total
    return normalize_shares(top1_c)


def _round_continent_shares(raw: dict[str, float]) -> dict[str, float]:
    """Scale positive continent shares to 100 and round to tenths that sum to 100.0."""
    total = sum(v for v in raw.values() if v > 0)
    if total <= 0:
        return {}
    tenths = {k: (v / total) * 1000.0 for k, v in raw.items() if v > 0}
    base = {k: int(v) for k, v in tenths.items()}
    leftover = 1000 - sum(base.values())
    order = sorted(tenths, key=lambda k: (tenths[k] - base[k], tenths[k]), reverse=True)
    for i in range(max(0, leftover)):
        base[order[i % len(order)]] += 1
    return {k: base[k] / 10.0 for k, v in base.items() if v > 0}


def compute_bins(max_share_pct: float) -> list[list[int]]:
    hi = max(1200, int(round(max_share_pct * 100)))
    step = max(200, hi // 5)
    return [
        [100, step],
        [step, step * 2],
        [step * 2, step * 3],
        [step * 3, step * 4],
        [step * 4, hi + 100],
    ]


def classify_pattern(top5: list[dict]) -> tuple[str, str]:
    if not top5:
        return ("多元共生", "multipolar")
    c1, s1 = top5[0]["cc"], top5[0]["share"]
    c2, s2 = (top5[1]["cc"], top5[1]["share"]) if len(top5) > 1 else ("", 0.0)
    s3 = top5[2]["share"] if len(top5) > 2 else 0.0
    top2 = {c1, c2}
    top3 = {x["cc"] for x in top5[:3]}

    if top2 == {"US", "GB"} and (s1 + s2) >= 48.0 and s2 >= 15.0 and s3 < 12.0:
        return ("英美双核", "us-cn")
    if top2 == {"FR", "DE"} and (s1 + s2) >= 34.0:
        return ("法德双核", "us-cn")
    if top2 == {"US", "CN"} and (s1 + s2) >= 42.0 and s2 >= 14.0:
        return ("中美双雄", "us-cn")
    if s1 >= 34.0 and (s1 / max(s2, 0.1)) >= 1.75:
        if c1 == "US":
            return ("美国引领", "us-lead")
        if c1 == "CN":
            return ("中国领跑", "cn-lead")
        if c1 == "JP":
            return ("日本领跑", "jp-lead")
        if c1 == "FR":
            return ("法国引领", "beacon")
        if c1 == "GB":
            return ("英国引领", "us-lead")
    if top3 & SMALL_BEACONS:
        return ("多极·灯塔", "beacon")
    return ("多元共生", "multipolar")


def main():
    legacy = "--legacy60" in sys.argv
    fields = FIELDS_H if legacy else FIELDS_96
    domains = DOMAINS_H if legacy else DOMAINS_96
    enrich_names = ["enrich_01_20.json", "enrich_21_40.json", "enrich_41_60.json"]
    soviet_names = ["cache_soviet_60.json"]
    out_name = "full_60_data.json"
    write_iso = legacy
    if not legacy:
        enrich_names.append("enrich_61_96.json")
        soviet_names.append("cache_soviet_96.json")
        out_name = "full_96_data.json"

    enriched = {}
    for fname in enrich_names:
        p = SCRIPTS_DIR / fname
        if p.exists():
            enriched.update(json.loads(p.read_text(encoding="utf-8")))

    credits_path = WEB_DIR / "data" / "photo_credits.json"
    photo_credits = json.loads(credits_path.read_text(encoding="utf-8")) if credits_path.exists() else {}

    soviet_cache = {}
    for fname in soviet_names:
        soviet_cache_path = WEB_DIR / "data" / fname
        if soviet_cache_path.exists():
            soviet_cache.update(json.loads(soviet_cache_path.read_text(encoding="utf-8")))
    print(f"Loaded OpenAlex 1950-1991 Soviet cache for {len(soviet_cache)} fields")

    fields_out = []
    global_total_works = 0
    top1_counter = Counter()
    pattern_counter = Counter()

    share_failures = []
    missing_track_a = []
    for cfg in fields:
        slug = cfg["slug"]
        item = enriched.get(slug, {})

        profile = resolve_profile(cfg)
        w_research, w_honors, w_qs, sub_a_weights, track_label = PROFILE_META[profile]
        w_canon_inst = w_honors + w_qs

        cache_dir = CACHE_DIR if cfg.get("is_legacy_60", True) else CACHE_96_DIR
        # Pillar 1 (Outputs — V4.2 Anti-Anglophone-Bias Standard):
        #   - humanities & arts: 0% English SCImago journal bias (OpenAlex Multilingual 65-70% books+non_en)
        #   - social_basic: 20% SCImago | social_applied: 30% SCImago
        #   - Philosophy fields (01-09): integrate SEP Peer-Reviewed Post-1945 Canon (60% for non-Anglophone 02/03/04/08, 35% for 01/05/06/07/09)
        total_all, total_c15, oa_track = load_openalex_track(slug, soviet_cache.get(slug), cache_dir, sub_a_weights)
        global_total_works += total_all
        sep_path = WEB_DIR / "data" / "cache_sep_canon.json"
        SEP_PRIMARY_SLUGS = {"continental-philosophy", "postmodern-french-theory", "marxist-critical-philosophy", "east-asian-philosophy"}
        SEP_PHIL_SLUGS = SEP_PRIMARY_SLUGS | {"analytic-philosophy", "political-philosophy", "philosophy-of-science", "ethics-bioethics", "eco-philosophy-anthropocene"}
        sep_sh = {}
        if slug in SEP_PHIL_SLUGS and sep_path.exists():
            _sep_all = json.loads(sep_path.read_text(encoding="utf-8"))
            sep_sh = normalize_shares((_sep_all.get(slug) or {}).get("shares") or {})

        if sep_sh and oa_track:
            if slug == "east-asian-philosophy":
                w_sep = 0.30
            elif slug in SEP_PRIMARY_SLUGS:
                w_sep = 0.60
            else:
                w_sep = 0.35
            a_ccs = set(oa_track) | set(sep_sh)
            track_a = normalize_shares({cc: (1.0 - w_sep) * oa_track.get(cc, 0.0) + w_sep * sep_sh.get(cc, 0.0) for cc in a_ccs})
        elif profile in ("humanities", "arts"):
            track_a = oa_track
        else:
            scimago_sh = normalize_shares(compute_scimago_shares(slug, cfg.get("domain_zh", "")))
            if scimago_sh and oa_track:
                w_scimago = 0.20 if profile == "social_basic" else 0.30
                w_oa = 1.0 - w_scimago
                a_ccs = set(oa_track) | set(scimago_sh)
                track_a = normalize_shares({
                    cc: w_oa * oa_track.get(cc, 0.0) + w_scimago * scimago_sh.get(cc, 0.0)
                    for cc in a_ccs
                })
            else:
                track_a = oa_track

        # Pillar 2 (100% Pure External Objective Impact) + Pillar 3 (100% Pure External Objective Institutions)
        # Zero subjective curated milestones/books/hubs in scoring!
        oa_t1 = load_openalex_top1pct(slug, soviet_cache.get(slug)) or track_a
        if slug == "east-asian-philosophy" and sep_sh:
            ea_ccs = set(sep_sh) | set(oa_t1)
            top1pct_sh = normalize_shares({cc: 0.35 * sep_sh.get(cc, 0.0) + 0.65 * oa_t1.get(cc, 0.0) for cc in ea_ccs})
        else:
            top1pct_sh = sep_sh or oa_t1
        inst_sh = normalize_shares(compute_institution_shares(slug))
        canon_sh = normalize_shares(compute_canon_shares(slug, item, top1pct_sh))
        b_ccs = set(inst_sh) | set(canon_sh)
        w_inst_rel = w_qs / max(w_canon_inst, 1e-9)
        w_hon_rel = w_honors / max(w_canon_inst, 1e-9)
        track_b = normalize_shares({
            cc: w_inst_rel * inst_sh.get(cc, 0.0) + w_hon_rel * canon_sh.get(cc, 0.0)
            for cc in b_ccs
        })

        # Composite score (Donut includes historical SU; Map & Continents strictly exclude SU)
        all_ccs = set(track_a) | set(track_b)
        comp = normalize_shares({
            cc: w_research * track_a.get(cc, 0.0) + w_canon_inst * track_b.get(cc, 0.0)
            for cc in all_ccs
        })
        comp_sorted = sorted(comp.items(), key=lambda x: x[1], reverse=True)

        # Map choropleth: extant sovereign nations only (never map dissolved USSR onto modern borders)
        extant_comp = normalize_shares({cc: sh for cc, sh in comp.items() if cc not in HISTORICAL_CCS})
        extant_sorted = sorted(extant_comp.items(), key=lambda x: x[1], reverse=True)

        top5 = [
            {
                "cc": cc,
                "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0],
                "share": round(sh, 1),
                "is_historical": cc in HISTORICAL_CCS,
            }
            for cc, sh in comp_sorted[:5]
        ]
        has_soviet_in_top5 = any(x["cc"] == "SU" for x in top5)
        science_top3 = [
            {
                "cc": cc,
                "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0],
                "share": round(sh, 1),
            }
            for cc, sh in sorted(track_a.items(), key=lambda x: x[1], reverse=True)[:3]
        ]
        industry_top3 = [
            {
                "cc": cc,
                "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0],
                "share": round(sh, 1),
            }
            for cc, sh in sorted(track_b.items(), key=lambda x: x[1], reverse=True)[:3]
        ]

        # Six inhabited continents. Unlisted codes are dust and are dropped, then the
        # six shares are scaled to 100 and rounded so the printed tenths sum to 100.0.
        cont_acc = defaultdict(float)
        unmapped = 0.0
        for cc, sh in extant_comp.items():
            cont = CONTINENT_BY_CC.get(cc)
            if cont in SIX_CONTINENTS:
                cont_acc[cont] += sh
            else:
                unmapped += sh
        if unmapped > 0.5:
            share_failures.append(f"{slug} unmapped-continent={unmapped:.1f}")
        continents_pct = _round_continent_shares(cont_acc)
        cont_sum = round(sum(continents_pct.values()), 1)
        if continents_pct and abs(cont_sum - 100.0) > 0.1:
            share_failures.append(f"{slug} continents={cont_sum}")

        extant_top5 = [
            {
                "cc": cc,
                "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0],
                "share": round(sh, 1),
            }
            for cc, sh in extant_sorted[:5]
        ]
        pattern_label, pattern_key = classify_pattern(extant_top5)
        top1_cc = top5[0]["cc"]
        top1_zh = top5[0]["name_zh"]
        top1_share = top5[0]["share"]
        top3_share = round(sum(x["share"] for x in top5[:3]), 1)
        major_players = sum(1 for _, sh in comp_sorted if sh >= 2.0)

        comp_sum = round(sum(comp.values()), 4)
        if comp and abs(comp_sum - 100.0) > 0.05:
            share_failures.append(f"{slug}={comp_sum}")
        if total_c15 <= 0:
            missing_track_a.append(slug)

        top1_counter[top1_cc] += 1
        pattern_counter[pattern_label] += 1

        countries_int = {cc: int(round(sh * 100)) for cc, sh in extant_comp.items()}
        extant_max_share = extant_sorted[0][1] if extant_sorted else top1_share
        bins = compute_bins(extant_max_share)

        photo_meta = photo_credits.get(slug)
        if photo_meta and not (WEB_DIR / photo_meta.get("file", "").lstrip("./")).exists():
            photo_meta = None

        first_giant = (item.get("industry_giants") or [""])[0]
        cc_match = re.search(r"\(([^)]+)\)\s*$", first_giant)
        cc_hint = cc_match.group(1).strip() if cc_match else ""
        clean_giant = re.sub(r"\s*\([^)]+\)\s*$", "", first_giant).strip()
        book_m = re.search(r"^(.*?)《([^》]+)》", clean_giant)
        if book_m:
            lw_author = book_m.group(1).strip(" ··")
            lw_title = f"《{book_m.group(2).strip()}》"
        elif "·" in clean_giant:
            parts = clean_giant.split("·", 1)
            lw_author = parts[0].strip()
            lw_title = parts[1].strip()
        else:
            lw_author = clean_giant
            lw_title = cfg["name_zh"]
        lw_sub = f"{lw_author} ({cc_hint})" if (lw_author and cc_hint) else (lw_author or "标志性代表作")

        ext_tags = get_field_external_tags(slug)
        honors_tag = "/".join(ext_tags[:2]) if ext_tags else "经典学派"
        p_res = int(round(w_research * 100))
        p_hon = int(round(w_honors * 100))
        p_qs = int(round(w_qs * 100))
        industry_source_str = f"著述(OA+Scopus) {p_res}% · {honors_tag} {p_hon}% · 学科建制 {p_qs}%"

        fields_out.append({
            "index": cfg["index"],
            "slug": slug,
            "name_zh": cfg["name_zh"],
            "name_en": cfg["name_en"],
            "domain_zh": cfg["domain_zh"],
            "accent": cfg.get("domain_color") or DOMAIN_COLOR_MAP[cfg["domain_zh"]],
            "is_gold": top1_share >= 40.0,
            "track_type": "dual",
            "profile": profile,
            "track_label": track_label,
            "weights": {
                "science": p_res,
                "industry": int(round(w_canon_inst * 100)),
                "honors": p_hon,
                "qs": p_qs,
            },
            "pattern_label": pattern_label,
            "pattern_key": pattern_key,
            "industry_source": industry_source_str,
            "wipo_pct": None,
            "science_hubs": item.get("science_hubs", []),
            "industry_giants": item.get("industry_giants", []),
            "beacon_titles": item.get("beacon_titles") or ["核心学派与学术重镇", "代表人物与传世名作"],
            "milestones": item.get("milestones", [])[:15],
            "narrative": item.get("narrative", ""),
            "proposition": item.get("proposition", ""),
            "pattern_tag": item.get("pattern_tag", ""),
            "hubs": item.get("hubs", []),
            "subgroup_zh": cfg.get("subgroup_zh", ""),
            "part_zh": cfg.get("part_zh", ""),
            "part_id": cfg.get("part_id", ""),
            "photo": photo_meta,
            "image_motif": "neural",
            "image_caption": cfg["name_en"],
            "kpis": {
                "total_works": total_all,
                "cited15_works": total_c15,
                "landmark_work": {"title": lw_title, "sub": lw_sub},
                "country_count": len(comp),
                "top_country_cc": top1_cc,
                "top_country_zh": top1_zh,
                "top_country_share": top1_share,
                "top3_share": top3_share,
                "major_players": major_players,
                "wipo_volume": 0,
                "reality_kpi": item.get("key_stat"),
            },
            "countries": countries_int,
            "bins": bins,
            "top5": top5,
            "others": {"share": round(max(0.0, 100.0 - sum(x["share"] for x in top5)), 1)},
            "science_top3": science_top3,
            "industry_top3": industry_top3,
            "continents": continents_pct,
            "has_soviet_in_top5": has_soviet_in_top5,
        })

    leader_summary = [
        {"cc": cc, "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0], "count": cnt}
        for cc, cnt in top1_counter.most_common()
    ]

    out_payload = {
        "meta": {
            "window": "1950–2026",
            "methodology": "OpenAlex 1950-2025 High-Impact Research × (QS Subject 2025 Top 30 + International Prizes & Post-1950 Canon Entities)",
            "global_total_works": global_total_works,
            "domains": [{"name_zh": n, "color": c} for n, c in domains],
            "leader_summary": leader_summary,
            "pattern_summary": dict(pattern_counter),
        },
        "intro_points": INTRO_POINTS,
        "fields": fields_out,
    }

    out_json = WEB_DIR / "data" / out_name
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(out_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    if write_iso:
        iso_js_path = WEB_DIR / "js" / "iso_map.js"
        iso_text = iso_js_path.read_text(encoding="utf-8")
        all60_js = json.dumps(
            [{"idx": f["index"], "zh": f["name_zh"], "gold": f["is_gold"]} for f in fields_out],
            ensure_ascii=False,
        )
        iso_text = re.sub(
            r"window\.ALL_60_FIELDS\s*=\s*\[[\s\S]*?\];",
            f"window.ALL_60_FIELDS = {all60_js};",
            iso_text,
        )
        iso_js_path.write_text(iso_text, encoding="utf-8")

    print(f"Built {out_json}: {len(fields_out)} fields | total_works={global_total_works:,}")
    if share_failures:
        print("Share sum != 100:", ", ".join(share_failures))
    else:
        print("Share conservation: every field sums to 100.0%")
    if missing_track_a:
        print("Missing Track A:", ", ".join(missing_track_a))
    print("Top-1 distribution:", leader_summary)
    print("Pattern distribution:", dict(pattern_counter))
    print("\nSample dual-track verification (decimal precision check):")
    for idx_show in (0, 1, 6, 15, 30, 53, 56):
        f = fields_out[idx_show]
        a_str = ", ".join(f"{x['name_zh']} {x['share']}%" for x in f["science_top3"])
        b_str = ", ".join(f"{x['name_zh']} {x['share']}%" for x in f["industry_top3"])
        c_str = ", ".join(f"{x['name_zh']} {x['share']}%" for x in f["top5"][:3])
        print(f"  {f['index']} {f['name_zh']} [{f['profile']}]")
        print(f"     研究轨(OpenAlex): {a_str}")
        print(f"     建制典范轨(QS+奖): {b_str}")
        print(f"     综合 Top3:        {c_str}  ({f['pattern_label']})")


if __name__ == "__main__":
    main()
