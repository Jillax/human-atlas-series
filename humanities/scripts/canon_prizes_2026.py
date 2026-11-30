#!/usr/bin/env python3
"""
International Highest Honors, Official Domain Indicators & Post-1950 Canon Entity Counter.
Loads verified external official datasets directly from:
  - external_batch1_official_indicators.json (UNESCO, WIPO Hague, UNCTAD, RePEc, UTD, Think Tanks, ICJ, ICC, Top Museums)
  - external_batch2_prizes.json (Nobel Econ/Lit, Pritzker, Cannes/Venice/Berlin, Skytte, Holberg, Berggruen/Kluge, Rumelhart)
Blends them transparently with structured post-1950 field canon entities (hubs, landmark works, milestones).
"""

from collections import defaultdict
import json
import math
import re
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
BATCH1_PATH = SCRIPTS_DIR / "external_batch1_official_indicators.json"
BATCH2_PATH = SCRIPTS_DIR / "external_batch2_prizes.json"
BATCH4_PATH = SCRIPTS_DIR / "external_batch4_specialized_prizes.json"
BATCH5_PATH = SCRIPTS_DIR / "external_batch5_96_prizes.json"

# Historical/legacy code normalization (SU is preserved as historical USSR!)
CC_REMAP = {
    "UK": "GB",
    "DD": "DE",  # East Germany -> DE
    "CS": "CZ",  # Czechoslovakia -> CZ
}

# Fallback for Praemium Imperiale (not in batch2 yet)
PRAEMIUM_ART_FALLBACK = {
    "US": 24, "FR": 14, "JP": 14, "DE": 12, "GB": 11, "IT": 9, "ES": 4,
    "CH": 3, "AT": 3, "NL": 2, "RU": 2, "KR": 2, "CN": 2, "SE": 2, "HU": 2,
    "PL": 2, "AR": 2, "BR": 2, "CA": 2, "DK": 1, "FI": 1, "BE": 1, "IN": 1, "AU": 1, "GR": 1,
}


def _norm_counts(raw: dict[str, float], power: float = 1.0) -> dict[str, float]:
    acc = defaultdict(float)
    for k, v in (raw or {}).items():
        cc = CC_REMAP.get(k.upper(), k.upper())
        val = float(v)
        if val > 0:
            acc[cc] += (val ** power)
    tot = sum(acc.values())
    return {cc: (v / tot) * 100.0 for cc, v in acc.items()} if tot > 0 else {}


def _load_external_pools() -> dict[str, dict[str, float]]:
    pools: dict[str, dict[str, float]] = {}

    b1 = json.loads(BATCH1_PATH.read_text(encoding="utf-8")) if BATCH1_PATH.exists() else {}
    b2 = json.loads(BATCH2_PATH.read_text(encoding="utf-8")) if BATCH2_PATH.exists() else {}
    b4 = json.loads(BATCH4_PATH.read_text(encoding="utf-8")) if BATCH4_PATH.exists() else {}
    b5 = json.loads(BATCH5_PATH.read_text(encoding="utf-8")) if BATCH5_PATH.exists() else {}

    # --- Batch 1: Official Domain Indicators ---
    if b1.get("unesco_cultural_heritage", {}).get("counts"):
        pools["unesco_heritage"] = _norm_counts(b1["unesco_cultural_heritage"]["counts"])
    if b1.get("wipo_hague_industrial_design", {}).get("counts"):
        pools["wipo_hague"] = _norm_counts(b1["wipo_hague_industrial_design"]["counts"])
    if b1.get("unctad_creative_exports", {}).get("counts"):
        # Sublinear sqrt smoothing so pure manufacturing export volume does not overwhelm cultural influence
        pools["unctad_creative"] = _norm_counts(b1["unctad_creative_exports"]["counts"], power=0.5)
    if b1.get("repec_econ_top100", {}).get("counts"):
        pools["repec_econ"] = _norm_counts(b1["repec_econ_top100"]["counts"])
    if b1.get("utd_business_top100", {}).get("counts"):
        pools["utd_business"] = _norm_counts(b1["utd_business_top100"]["counts"])
    if b1.get("global_think_tanks_top100", {}).get("counts"):
        # Database inventory (not elite top-100 seats) -> sqrt smoothing
        pools["think_tanks"] = _norm_counts(b1["global_think_tanks_top100"]["counts"], power=0.5)
    if b1.get("icj_judges_1946_2025", {}).get("counts"):
        pools["icj_judges"] = _norm_counts(b1["icj_judges_1946_2025"]["counts"])
    if b1.get("icc_arbitration_seats_arbitrators", {}).get("counts"):
        pools["icc_arbitration"] = _norm_counts(b1["icc_arbitration_seats_arbitrators"]["counts"])

    # Top Museums: combine 50% museum seat count + 50% total attendance (including omitted #49 Art Institute of Chicago)
    mus = b1.get("top_museums_attendance", {})
    if mus.get("museums") and mus.get("attendance_sum_visitors"):
        m_cnt = dict(mus["museums"])
        m_att = dict(mus["attendance_sum_visitors"])
        omitted = mus.get("omitted_from_wikipedia_table")
        if omitted and omitted.get("cc") and omitted.get("visitors"):
            occ = omitted["cc"].upper()
            m_cnt[occ] = m_cnt.get(occ, 0) + 1
            m_att[occ] = m_att.get(occ, 0) + int(omitted["visitors"])
        p1 = _norm_counts(m_cnt)
        p2 = _norm_counts(m_att)
        pools["top_museums"] = _norm_counts({
            cc: 0.5 * p1.get(cc, 0.0) + 0.5 * p2.get(cc, 0.0) for cc in set(p1) | set(p2)
        })

    # --- Batch 2: Verified 1950-2025 International Prizes ---
    if b2.get("nobel_economics_1969_2025", {}).get("counts"):
        pools["nobel_econ"] = _norm_counts(b2["nobel_economics_1969_2025"]["counts"])
    if b2.get("nobel_literature_1950_2025", {}).get("counts"):
        pools["nobel_lit"] = _norm_counts(b2["nobel_literature_1950_2025"]["counts"])
    if b2.get("pritzker_architecture_1979_2025", {}).get("counts"):
        pools["pritzker"] = _norm_counts(b2["pritzker_architecture_1979_2025"]["counts"])
    if b2.get("skytte_political_science_1995_2025", {}).get("counts"):
        pools["skytte"] = _norm_counts(b2["skytte_political_science_1995_2025"]["counts"])
    if b2.get("holberg_prize_2004_2025", {}).get("counts"):
        pools["holberg"] = _norm_counts(b2["holberg_prize_2004_2025"]["counts"])
    if b2.get("rumelhart_prize_2001_2025", {}).get("counts"):
        pools["rumelhart"] = _norm_counts(b2["rumelhart_prize_2001_2025"]["counts"])

    # Combine Holberg + Berggruen + Kluge into unified verified humanities_prizes pool
    hum_raw = defaultdict(float)
    for k in ("holberg_prize_2004_2025", "berggruen_and_kluge_prizes"):
        for cc, val in (b2.get(k, {}).get("counts") or {}).items():
            hum_raw[cc] += float(val)
    if hum_raw:
        pools["humanities_prizes"] = _norm_counts(hum_raw)

    # Combine Cannes + Venice + Berlin Big-3 Film Festivals (239 winning films, co-production split)
    cin_raw = defaultdict(float)
    for k in ("cannes_palme_dor_1950_2025", "venice_golden_lion_1950_2025", "berlin_golden_bear_1950_2025"):
        for cc, val in (b2.get(k, {}).get("counts") or {}).items():
            cin_raw[cc] += float(val)
    if cin_raw:
        pools["big3_cinema"] = _norm_counts(cin_raw)

    # --- Batch 4: Verified Specialized Domain Prizes ---
    # Combine Huxley Memorial Medal (UK-anchored RAI, 75) + Malinowski Award (US-anchored SfAA, 55)
    # via 50/50 normalized blend to eliminate single-association home bias
    if b4.get("huxley_memorial_medal_1950_2025", {}).get("counts") and b4.get("malinowski_award_1973_2025", {}).get("counts"):
        hux = _norm_counts(b4["huxley_memorial_medal_1950_2025"]["counts"])
        mal = _norm_counts(b4["malinowski_award_1973_2025"]["counts"])
        pools["anthro_prizes"] = _norm_counts({
            cc: 0.55 * hux.get(cc, 0.0) + 0.45 * mal.get(cc, 0.0) for cc in set(hux) | set(mal)
        })
    if b4.get("vautrin_lud_prize_1991_2025", {}).get("counts"):
        pools["vautrin_lud"] = _norm_counts(b4["vautrin_lud_prize_1991_2025"]["counts"])
    if b4.get("blue_planet_prize_1992_2025", {}).get("counts"):
        pools["blue_planet"] = _norm_counts(b4["blue_planet_prize_1992_2025"]["counts"])
    if b4.get("world_press_photo_1955_2025", {}).get("counts"):
        pools["world_press_photo"] = _norm_counts(b4["world_press_photo_1955_2025"]["counts"])

    pools["praemium_art"] = _norm_counts(PRAEMIUM_ART_FALLBACK)

    # --- Batch 5: anchors for the 36 fields added in catalog_96 ---
    for key, pool_name in (
        ("rolf_schock_logic_philosophy", "rolf_schock"),
        ("acl_lifetime_achievement", "acl_lifetime"),
        ("hasselblad_photography_award", "hasselblad"),
        ("ibsen_and_venice_theatre", "theatre_prizes"),
        ("stockholm_criminology_prize", "stockholm_criminology"),
        ("yidan_education_prize", "yidan"),
        ("price_medal_scientometrics", "price_medal"),
    ):
        if b5.get(key, {}).get("counts"):
            pools[pool_name] = _norm_counts(b5[key]["counts"])

    wipo = b5.get("wipo_ip_filings_pct_trademark") or {}
    if wipo.get("pct_applications_by_origin"):
        pct = _norm_counts(wipo["pct_applications_by_origin"], power=0.5)
        madrid = _norm_counts(wipo.get("madrid_applications_by_origin") or {}, power=0.5)
        if madrid:
            pools["wipo_pct"] = _norm_counts({
                cc: 0.70 * pct.get(cc, 0.0) + 0.30 * madrid.get(cc, 0.0)
                for cc in set(pct) | set(madrid)
            })
        else:
            pools["wipo_pct"] = pct

    peace = b5.get("sipri_peace_research_nobel") or {}
    if peace.get("nobel_organization_counts") and peace.get("institute_seats"):
        nobel = _norm_counts(peace["nobel_organization_counts"])
        seats = _norm_counts(peace["institute_seats"])
        pools["peace_research"] = _norm_counts({
            cc: 0.60 * nobel.get(cc, 0.0) + 0.40 * seats.get(cc, 0.0)
            for cc in set(nobel) | set(seats)
        })

    if b5.get("ft_global_mba_research_top50", {}).get("counts"):
        pools["ft_research"] = _norm_counts(b5["ft_global_mba_research_top50"]["counts"])
    return pools


EXTERNAL_POOLS = _load_external_pools()

# Per-field external benchmark bindings: list of (pool_key, weight_within_canon_layer, short_zh_tag)
# Remaining weight (1 - sum(weights)) comes from structured post-1950 field canon entities.
FIELD_EXTERNAL_BINDINGS: dict[str, list[tuple[str, float, str]]] = {
    # Ⅰ. Philosophy
    "analytic-philosophy":         [("humanities_prizes", 0.25, "霍尔堡/伯格鲁恩"), ("rolf_schock", 0.15, "肖克逻辑哲学奖")],
    "continental-philosophy":      [("humanities_prizes", 0.20, "霍尔堡/克鲁格")],
    "ethics-bioethics":            [("humanities_prizes", 0.25, "伯格鲁恩/霍尔堡")],
    "political-philosophy":        [("humanities_prizes", 0.20, "伯格鲁恩/霍尔堡"), ("skytte", 0.15, "Skytte奖")],
    "philosophy-of-science":       [("humanities_prizes", 0.20, "霍尔堡/克鲁格")],
    "philosophy-of-mind-ai":       [("rumelhart", 0.20, "鲁梅尔哈特奖"), ("humanities_prizes", 0.10, "伯格鲁恩")],
    # Ⅱ. History & Archaeology
    "modern-archaeology":          [("unesco_heritage", 0.30, "UNESCO遗产")],
    "global-history":              [("humanities_prizes", 0.20, "霍尔堡/克鲁格")],
    "economic-history":            [("nobel_econ", 0.20, "诺贝尔经济学奖")],
    "intellectual-history":        [("humanities_prizes", 0.20, "霍尔堡/克鲁格")],
    "environmental-history":       [("blue_planet", 0.35, "蓝星球奖")],
    "cultural-heritage-museology": [("unesco_heritage", 0.35, "UNESCO遗产"), ("top_museums", 0.25, "全球Top50博物馆")],
    # Ⅲ. Economics & Management
    "microeconomics-game-theory":  [("nobel_econ", 0.35, "诺贝尔经济学奖"), ("repec_econ", 0.25, "RePEc Top100")],
    "macroeconomics":              [("nobel_econ", 0.35, "诺贝尔经济学奖"), ("repec_econ", 0.25, "RePEc Top100")],
    "econometrics-causality":      [("nobel_econ", 0.30, "诺贝尔经济学奖"), ("repec_econ", 0.30, "RePEc Top100")],
    "modern-finance":              [("nobel_econ", 0.25, "诺贝尔经济学奖"), ("utd_business", 0.25, "UTD商学院Top100"), ("repec_econ", 0.15, "RePEc")],
    "international-trade":         [("nobel_econ", 0.25, "诺贝尔经济学奖"), ("repec_econ", 0.25, "RePEc Top100")],
    "institutional-dev-econ":      [("nobel_econ", 0.30, "诺贝尔经济学奖"), ("repec_econ", 0.20, "RePEc Top100")],
    "behavioral-economics":        [("nobel_econ", 0.30, "诺贝尔经济学奖"), ("repec_econ", 0.20, "RePEc Top100")],
    "modern-management":           [("utd_business", 0.50, "UTD商学院Top100"), ("ft_research", 0.15, "FT商学院研究榜")],
    # Ⅳ. Politics, Law & Global Governance
    "comparative-politics":        [("skytte", 0.35, "Skytte政治学奖")],
    "public-policy-governance":    [("skytte", 0.20, "Skytte政治学奖"), ("think_tanks", 0.20, "全球智库库")],
    "international-relations":     [("skytte", 0.20, "Skytte政治学奖"), ("think_tanks", 0.20, "全球智库库")],
    "jurisprudence-rule-of-law":   [("icj_judges", 0.25, "国际法院ICJ"), ("holberg", 0.15, "霍尔堡奖")],
    "international-law":           [("icj_judges", 0.30, "国际法院ICJ"), ("icc_arbitration", 0.30, "ICC国际仲裁")],
    "law-and-economics":           [("icc_arbitration", 0.20, "ICC仲裁"), ("repec_econ", 0.20, "RePEc")],
    # Ⅴ. Sociology & Anthropology
    "social-theory":               [("humanities_prizes", 0.25, "霍尔堡/克鲁格")],
    "cultural-anthropology":       [("anthro_prizes", 0.40, "赫胥黎/马林诺夫斯基奖")],
    "urban-sociology":             [("vautrin_lud", 0.35, "吕德地理学奖")],
    # Ⅵ. Psychology & Cognitive Science
    "cognitive-revolution":        [("rumelhart", 0.35, "鲁梅尔哈特奖")],
    "neuropsychology-decision":    [("rumelhart", 0.30, "鲁梅尔哈特奖")],
    "social-psychology":           [("rumelhart", 0.20, "鲁梅尔哈特奖")],
    # Ⅶ. Language, Literature & Media
    "literary-theory":             [("nobel_lit", 0.25, "诺贝尔文学奖")],
    "world-literature":            [("nobel_lit", 0.45, "诺贝尔文学奖")],
    "media-communication":         [("world_press_photo", 0.25, "荷赛新闻奖")],
    "journalism-public-opinion":   [("world_press_photo", 0.35, "荷赛新闻奖")],
    # Ⅷ. Art, Architecture & Culture
    "contemporary-art-history":    [("top_museums", 0.30, "全球Top50博物馆"), ("praemium_art", 0.25, "世界文化奖")],
    "contemporary-architecture":   [("pritzker", 0.45, "普利兹克奖")],
    "urban-planning-landscape":    [("pritzker", 0.25, "普利兹克奖"), ("vautrin_lud", 0.25, "吕德地理学奖")],
    "industrial-ux-design":        [("wipo_hague", 0.40, "WIPO海牙设计"), ("unctad_creative", 0.15, "UNCTAD创意贸易")],
    "film-theory-cinema":          [("big3_cinema", 0.50, "欧洲三大电影节")],
    "musicology-sound":            [("praemium_art", 0.35, "世界文化奖")],
    "cultural-studies-pop":        [("unctad_creative", 0.25, "UNCTAD创意贸易")],
    # Fields added in catalog_96. Legacy slugs above are unchanged except the two
    # anchors (Schock, FT research) that the task book assigns to them.
    "formal-logic":                    [("rolf_schock", 0.40, "肖克逻辑哲学奖")],
    "computational-corpus-linguistics":[("acl_lifetime", 0.40, "ACL终身成就奖")],
    "visual-design-photo-fashion":     [("hasselblad", 0.40, "哈苏摄影奖")],
    "theatre-dance-performing-arts":   [("theatre_prizes", 0.45, "易卜生奖/威尼斯戏剧金狮")],
    "criminal-law-criminology":        [("stockholm_criminology", 0.40, "斯德哥尔摩犯罪学奖")],
    "education-philosophy-curriculum": [("yidan", 0.35, "一丹教育奖")],
    "higher-education-studies":        [("yidan", 0.35, "一丹教育奖")],
    "comparative-education-policy":    [("yidan", 0.35, "一丹教育奖")],
    "learning-sciences-edtech":        [("yidan", 0.35, "一丹教育奖")],
    "library-info-scientometrics":     [("price_medal", 0.40, "普赖斯科学计量奖")],
    "intellectual-property-law":       [("wipo_pct", 0.35, "WIPO PCT/马德里")],
    "innovation-entrepreneurship":     [("ft_research", 0.25, "FT商学院研究榜"), ("wipo_pct", 0.20, "WIPO PCT")],
    "global-governance-orgs":          [("peace_research", 0.30, "和平研究/诺贝尔和平奖")],
    "peace-conflict-studies":          [("peace_research", 0.40, "和平研究/诺贝尔和平奖")],
    "organizational-behavior-theory":  [("ft_research", 0.30, "FT商学院研究榜")],
    "marketing-consumer-behavior":     [("ft_research", 0.30, "FT商学院研究榜")],
    "accounting-corporate-governance": [("ft_research", 0.30, "FT商学院研究榜")],
    "operations-supply-chain":         [("ft_research", 0.25, "FT商学院研究榜")],
}

# Chinese country abbreviation -> ISO alpha-2 map for parsing milestones/hubs/works
ZH_ABBR_TO_CC = {
    "美": "US", "美国": "US", "英": "GB", "英国": "GB", "法": "FR", "法国": "FR",
    "德": "DE", "德国": "DE", "中": "CN", "中国": "CN", "日": "JP", "日本": "JP",
    "意": "IT", "意大利": "IT", "俄": "RU", "俄罗斯": "RU", "苏": "SU", "苏联": "SU",
    "加": "CA", "加拿大": "CA", "澳": "AU", "澳大利亚": "AU", "瑞": "CH", "瑞士": "CH",
    "荷": "NL", "荷兰": "NL", "瑞典": "SE", "奥": "AT", "奥地利": "AT", "印": "IN", "印度": "IN",
    "西": "ES", "西班牙": "ES", "巴": "BR", "巴西": "BR", "阿": "AR", "阿根廷": "AR",
    "韩": "KR", "韩国": "KR", "以": "IL", "以色列": "IL", "丹": "DK", "丹麦": "DK",
    "挪": "NO", "挪威": "NO", "比": "BE", "比利时": "BE", "新": "SG", "新加坡": "SG",
    "波": "PL", "波兰": "PL", "希": "GR", "希腊": "GR", "埃": "EG", "埃及": "EG",
    "墨": "MX", "墨西哥": "MX", "葡": "PT", "葡萄牙": "PT", "爱": "IE", "爱尔兰": "IE",
    "芬": "FI", "芬兰": "FI", "纽": "NZ", "新西兰": "NZ", "南非": "ZA", "土": "TR", "土耳其": "TR",
    "哥": "CO", "哥伦比亚": "CO", "智": "CL", "智利": "CL", "秘": "PE", "秘鲁": "PE",
    "捷": "CZ", "捷克": "CZ", "匈": "HU", "匈牙利": "HU", "斯": "SI", "斯洛文尼亚": "SI",
    "尼": "NG", "尼日利亚": "NG", "肯": "KE", "肯尼亚": "KE", "伊朗": "IR", "印尼": "ID",
    "欧": "DE", "欧盟": "DE", "港": "CN", "台": "CN", "中国香港": "CN", "中国台湾": "CN",
    "美英": "US/GB", "英美": "GB/US", "法德": "FR/DE", "德法": "DE/FR", "中日": "CN/JP",
}

PAREN_RE = re.compile(r"[（(]([^）)]+)[）)]\s*$")


def _extract_ccs(text: str) -> list[str]:
    m = PAREN_RE.search(text.strip())
    if not m:
        return []
    inner = m.group(1).strip()
    tokens = re.split(r"[/·、,，\s]+", inner)
    ccs = []
    for tok in tokens:
        tok = tok.strip()
        if not tok:
            continue
        mapped = ZH_ABBR_TO_CC.get(tok)
        if mapped:
            for part in mapped.split("/"):
                ccs.append(part)
    return ccs


def get_field_external_tags(slug: str) -> list[str]:
    return [tag for _, _, tag in FIELD_EXTERNAL_BINDINGS.get(slug, [])]


def compute_canon_shares(slug: str, item: dict) -> dict[str, float]:
    """
    Compute normalized country shares (%) blending:
      - Verified external prizes & official domain indicators (Batch 1 + Batch 2)
      - Structured post-1950 field canon entities (landmark works w=2.5, hubs w=2.0, milestones w=1.0)
    """
    entity_acc = defaultdict(float)

    for text in item.get("industry_giants", []):
        ccs = _extract_ccs(text)
        if ccs:
            w = 2.5 / len(ccs)
            for cc in ccs:
                entity_acc[cc] += w

    for text in item.get("science_hubs", []):
        ccs = _extract_ccs(text)
        if ccs:
            w = 2.0 / len(ccs)
            for cc in ccs:
                entity_acc[cc] += w

    for ms in item.get("milestones", []):
        ccs = _extract_ccs(ms.get("text", ""))
        if ccs:
            w = 1.0 / len(ccs)
            for cc in ccs:
                entity_acc[cc] += w

    e_tot = sum(entity_acc.values())
    entity_pct = {cc: (v / e_tot) * 100.0 for cc, v in entity_acc.items()} if e_tot > 0 else {}

    bindings = FIELD_EXTERNAL_BINDINGS.get(slug, [])
    if not bindings:
        return entity_pct

    ext_weight_sum = 0.0
    blended = defaultdict(float)
    for pool_key, w, _ in bindings:
        pool = EXTERNAL_POOLS.get(pool_key)
        if not pool:
            continue
        ext_weight_sum += w
        for cc, pct in pool.items():
            blended[cc] += w * pct

    w_entity = max(0.0, 1.0 - ext_weight_sum)
    if w_entity > 0:
        for cc, pct in entity_pct.items():
            blended[cc] += w_entity * pct

    b_tot = sum(blended.values())
    return {cc: (v / b_tot) * 100.0 for cc, v in blended.items()} if b_tot > 0 else {}
