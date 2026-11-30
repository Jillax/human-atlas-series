#!/usr/bin/env python3
"""
V5.0 Master Catalog: Panorama of Modern Human Science & Technology (1950-2026)
9 Balanced Domains x 8 Fields = 72 Core Fields (6x12 Summary Matrix).

Reuses the 58 retained V4 fields cleanly and integrates 14 newly added / split
civilization pillars (applied-math, cloud-computing, rf-radar, mining-geo,
gnss-remote-sensing, oil-gas, ceramics-glass, climate-meteorology,
geology-seismology, polar-water, crop-science, precision-agri,
livestock-aquaculture, food-science).
"""

import copy
from fields_catalog_v4 import FIELDS_V4, TRACK_WEIGHTS

# 9 mutually distinct editorial domain hues (7-char crisp domain titles)
DOMAINS_V5 = [
    ("数理基石与宇宙", "#6482FA"),  # Ⅰ. 深空靛蓝 (230°)
    ("算力与数字智能", "#2CCDB9"),  # Ⅱ. 量子青绿 (172°)
    ("半导体与光电子", "#AE72F4"),  # Ⅲ. 极紫外紫 (270°)
    ("先进制造与重工", "#F57C36"),  # Ⅳ. 熔炉精工橙 (24°)
    ("空天探索与交通", "#38B6F0"),  # Ⅴ. 苍穹天蓝 (198°)
    ("能源体系与电网", "#EAB839"),  # Ⅵ. 电网琥珀金 (48°)
    ("新材料与大化工", "#E86DB8"),  # Ⅶ. 分子品红 (325°)
    ("生命科学与医学", "#EE5266"),  # Ⅷ. 生命绯红 (353°)
    ("地球家园与农牧", "#48C76A"),  # Ⅸ. 地球生态绿 (135°)
]

_V4_BY_SLUG = {f["slug"]: f for f in FIELDS_V4}

_NEW_V5_DEFS = {
    "applied-math": {
        "slug": "applied-math", "name_zh": "应用数学与复杂系统", "name_en": "Applied Mathematics & Complex Systems",
        "track_type": "science", "cache_slugs": ["applied-math"], "photo_slug": "applied-math",
        "wipo_field": None, "industry_source": "阿贝尔奖/高斯奖、最优控制与复杂系统底座",
    },
    "cloud-computing": {
        "slug": "cloud-computing", "name_zh": "云计算与数据中心", "name_en": "Cloud Computing & Hyperscale Data Centers",
        "track_type": "industry", "cache_slugs": ["cloud-computing", "software-systems"], "photo_slug": "cloud-computing",
        "wipo_field": "computer_technology", "industry_source": "2025 Synergy 全球公有云 IaaS/PaaS + 超大规模数据中心算力",
    },
    "rf-radar": {
        "slug": "rf-radar", "name_zh": "射频微波与雷达工程", "name_en": "RF Microwave & Phased-Array Radar",
        "track_type": "dual", "cache_slugs": ["rf-radar"], "photo_slug": "rf-radar",
        "wipo_field": "digital_communication", "industry_source": "2025 Yole 射频前端 + 全球相控阵雷达与毫米波系统",
    },
    "mining-geo": {
        "slug": "mining-geo", "name_zh": "现代采矿与深地资源", "name_en": "Modern Mining & Deep-Earth Resources",
        "track_type": "industry", "cache_slugs": ["mining-geo"], "photo_slug": "mining-geo",
        "wipo_field": None, "industry_source": "2025 全球矿山智能重机 + PwC Top 40 矿业产值",
    },
    "gnss-remote-sensing": {
        "slug": "gnss-remote-sensing", "name_zh": "卫星导航与空间遥感", "name_en": "GNSS Navigation & Earth Remote Sensing",
        "track_type": "dual", "cache_slugs": ["gnss-remote-sensing"], "photo_slug": "gnss-remote-sensing",
        "wipo_field": None, "industry_source": "2025 四大 GNSS 星座(GPS/北斗/伽利略/GLONASS) + 遥感/SAR 卫星",
    },
    "oil-gas": {
        "slug": "oil-gas", "name_zh": "油气勘探与深水开采", "name_en": "Oil & Gas Exploration & Deepwater Eng.",
        "track_type": "industry", "cache_slugs": ["oil-gas"], "photo_slug": "oil-gas",
        "wipo_field": None, "industry_source": "2025 Energy Institute 全球油气产量 + 油服/深水钻采工程",
    },
    "ceramics-glass": {
        "slug": "ceramics-glass", "name_zh": "先进陶瓷与特种玻璃", "name_en": "Advanced Ceramics & Specialty Glass",
        "track_type": "industry", "cache_slugs": ["ceramics-glass"], "photo_slug": "ceramics-glass",
        "wipo_field": "materials_metallurgy", "industry_source": "2025 全球电子/结构先进陶瓷 + 特种显示/光学玻璃市占",
    },
    "climate-meteorology": {
        "slug": "climate-meteorology", "name_zh": "大气科学与气候变化", "name_en": "Atmospheric & Climate Science",
        "track_type": "science", "cache_slugs": ["climate-meteorology"], "photo_slug": "climate-meteorology",
        "wipo_field": None, "industry_source": "ECMWF/NOAA 数值模式、气象卫星与 AI 气象大模型底座",
    },
    "geology-seismology": {
        "slug": "geology-seismology", "name_zh": "地质、地震与地球深部", "name_en": "Geology, Seismology & Deep Earth",
        "track_type": "science", "cache_slugs": ["geology-seismology"], "photo_slug": "geology-seismology",
        "wipo_field": None, "industry_source": "板块构造、全球地震监测预警网与深地/大洋钻探",
    },
    "polar-water": {
        "slug": "polar-water", "name_zh": "极地科学与水资源工程", "name_en": "Polar Science & Water Resources Eng.",
        "track_type": "science", "cache_slugs": ["polar-science", "water-resources"], "photo_slug": "polar-science",
        "wipo_field": None, "industry_source": "南北极古气候冰芯、核动力破冰船与大型跨流域调水/淡化",
    },
    "crop-science": {
        "slug": "crop-science", "name_zh": "作物育种与农业生物", "name_en": "Crop Breeding & Agri-Biotechnology",
        "track_type": "dual", "cache_slugs": ["crop-science"], "photo_slug": "crop-science",
        "wipo_field": "biotechnology", "industry_source": "2025 全球商业种业巨头市占 + 基因编辑作物育种专利",
    },
    "precision-agri": {
        "slug": "precision-agri", "name_zh": "精准农业与智慧农机", "name_en": "Precision Farming & Smart Machinery",
        "track_type": "industry", "cache_slugs": ["precision-agri"], "photo_slug": "precision-agri",
        "wipo_field": None, "industry_source": "2025 全球智能农机营收 + 农用无人机与荷兰设施温室",
    },
    "livestock-aquaculture": {
        "slug": "livestock-aquaculture", "name_zh": "现代畜牧与水产养殖", "name_en": "Modern Livestock & Aquaculture Science",
        "track_type": "dual", "cache_slugs": ["livestock-animal", "aquaculture"], "photo_slug": "aquaculture",
        "wipo_field": None, "industry_source": "2025 FAO 全球水产养殖 + 畜牧育种动保与深远海智能网箱",
    },
    "food-science": {
        "slug": "food-science", "name_zh": "食品工程与生物制造", "name_en": "Food Engineering & Precision Fermentation",
        "track_type": "dual", "cache_slugs": ["food-science"], "photo_slug": "food-science",
        "wipo_field": "food_chemistry", "industry_source": "2025 全球食品工业酶/无菌装备与精密发酵 + WIPO 专利",
    },
}

# Exact 9 x 8 = 72 ordered blueprint: (domain_idx, slug, optional overrides dict)
_BLUEPRINT_72 = [
    # Ⅰ. 数理基石与宇宙 (01-08)
    (0, "mathematics", {}),
    (0, "particle-nuclear", {}),
    (0, "condensed-matter", {}),
    (0, "astronomy", {}),
    (0, "quantum-tech", {}),
    (0, "optics-photonics", {}),
    (0, "metrology-horology", {}),
    (0, "applied-math", {}),

    # Ⅱ. 算力与数字智能 (09-16)
    (1, "ai-ml", {}),
    (1, "cv-graphics", {}),
    (1, "software-systems", {}),
    (1, "cloud-computing", {}),
    (1, "industrial-software", {}),
    (1, "hpc", {}),
    (1, "telecom-5g", {}),
    (1, "cybersecurity", {}),

    # Ⅲ. 半导体与光电子 (17-24)
    (2, "semiconductors", {}),
    (2, "photolithography", {}),
    (2, "packaging-power-semi", {}),
    (2, "displays", {}),
    (2, "sensors-mems", {}),
    (2, "silicon-photonics", {}),
    (2, "electronic-materials", {}),
    (2, "rf-radar", {}),

    # Ⅳ. 先进制造与重工 (25-32)
    (3, "robotics", {}),
    (3, "cnc-machine-tools", {}),
    (3, "industrial-automation", {}),
    (3, "additive-mfg", {}),
    (3, "aero-engines", {}),
    (3, "mechanical-thermal", {}),
    (3, "civil-megastructures", {}),
    (3, "mining-geo", {}),

    # Ⅴ. 空天探索与交通 (33-40)
    (4, "spaceflight", {}),
    (4, "gnss-remote-sensing", {}),
    (4, "aeronautics", {}),
    (4, "drones-low-altitude", {}),
    (4, "ev-autonomous", {}),
    (4, "high-speed-rail", {}),
    (4, "shipbuilding-marine", {}),
    (4, "oceanography", {}),

    # Ⅵ. 能源体系与电网 (41-48)
    (5, "oil-gas", {}),
    (5, "batteries", {}),
    (5, "solar-pv", {}),
    (5, "wind-hydro", {}),
    (5, "uhv-smart-grid", {}),
    (5, "nuclear-fission", {}),
    (5, "nuclear-fusion", {}),
    (5, "hydrogen", {
        "name_zh": "氢能、地热与长时储能",
        "name_en": "Hydrogen, Geothermal & Long-Duration Storage",
        "cache_slugs": ["hydrogen", "geothermal"],
        "industry_source": "2025 IEA 全球绿氢电解槽 + 地热与长时储能装机",
    }),

    # Ⅶ. 新材料与大化工 (49-56)
    (6, "organic-inorganic-chem", {}),
    (6, "analytical-physical-chem", {}),
    (6, "polymers", {}),
    (6, "metallurgy", {}),
    (6, "ceramics-glass", {}),
    (6, "nanotech", {}),
    (6, "rare-earths", {}),
    (6, "chem-engineering", {
        "name_zh": "石油化工与工业催化",
        "name_en": "Petrochemicals & Industrial Catalysis",
        "industry_source": "2025 全球乙烯石化产能 + C&EN Top 50 与 WIPO 工业催化专利",
    }),

    # Ⅷ. 生命科学与医学 (57-64)
    (7, "gene-editing", {}),
    (7, "biopharma-vaccines", {}),
    (7, "bioinformatics", {}),
    (7, "oncology", {}),
    (7, "immunology-id", {}),
    (7, "neuroscience", {}),
    (7, "bci-hci", {}),
    (7, "medtech-imaging", {}),

    # Ⅸ. 地球家园与农牧 (65-72)
    (8, "climate-meteorology", {}),
    (8, "geology-seismology", {}),
    (8, "polar-water", {}),
    (8, "env-carbon", {}),
    (8, "crop-science", {}),
    (8, "precision-agri", {}),
    (8, "livestock-aquaculture", {}),
    (8, "food-science", {}),
]


def _build_fields_v5() -> list[dict]:
    out = []
    for i, (dom_idx, slug, overrides) in enumerate(_BLUEPRINT_72, start=1):
        dom_zh, dom_color = DOMAINS_V5[dom_idx]
        if slug in _NEW_V5_DEFS:
            base = copy.deepcopy(_NEW_V5_DEFS[slug])
        else:
            base = copy.deepcopy(_V4_BY_SLUG[slug])
        base.update(overrides)
        base["index"] = f"{i:02d}"
        base["domain_zh"] = dom_zh
        base["accent"] = dom_color
        base.setdefault("is_gold", False)
        base.setdefault("science_hubs", [])
        base.setdefault("industry_giants", [])
        out.append(base)
    return out


FIELDS_V5 = _build_fields_v5()
assert len(FIELDS_V5) == 72, f"Expected 72 fields, got {len(FIELDS_V5)}"
