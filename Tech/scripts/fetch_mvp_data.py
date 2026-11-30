#!/usr/bin/env python3
"""
Fetch real, anti-inflation global science & technology distribution data from OpenAlex (CC0).

Methodology (Scheme C - Time-Tested Real Impact, 1950-2024):
- Window: 1950-2024 (75 years of modern science & technology, time-tested breakthroughs)
- Venue Lock: Strict whitelist of global flagship journals & premier conferences
  (Nature, Science, Cell, PNAS, The Lancet, NEJM + domain-specific Tier-1 venues)
- Impact Floor: cited_by_count > 20 (filters out zero/low-impact noise while keeping
  historic breakthroughs and recent high-impact works)
- Excludes retractions and paratext; pairs quantitative frontier output with curated
  real-world & theoretical milestones.
"""

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE_URL = "https://api.openalex.org"
HEADERS = {"User-Agent": "GlobalTechAtlasV2/2.0 (mailto:research@example.com)"}

# Global multidisciplinary flagships included in every field's elite whitelist
GLOBAL_FLAGSHIPS = [
    "S137773608",   # Nature
    "S3880285",     # Science
    "S125754415",   # PNAS
    "S110447773",   # Cell
    "S49861241",    # The Lancet
    "S62468778",    # NEJM
]

COMMON_BASE_FILTER = (
    "publication_year:1950-2024,"
    "type:article|book-chapter,"
    "is_retracted:false,"
    "cited_by_count:>20"
)

COUNTRY_META = {
    "US": ("美国", "北美"), "CN": ("中国", "亚洲"), "GB": ("英国", "欧洲"),
    "DE": ("德国", "欧洲"), "JP": ("日本", "亚洲"), "FR": ("法国", "欧洲"),
    "CA": ("加拿大", "北美"), "IT": ("意大利", "欧洲"), "AU": ("澳大利亚", "大洋洲"),
    "KR": ("韩国", "亚洲"), "NL": ("荷兰", "欧洲"), "CH": ("瑞士", "欧洲"),
    "ES": ("西班牙", "欧洲"), "IN": ("印度", "亚洲"), "BR": ("巴西", "南美"),
    "SE": ("瑞典", "欧洲"), "SG": ("新加坡", "亚洲"), "TW": ("中国台湾", "亚洲"),
    "RU": ("俄罗斯", "欧洲"), "BE": ("比利时", "欧洲"), "DK": ("丹麦", "欧洲"),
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
    "JM": ("牙买加", "北美"), "KZ": ("哈萨克斯坦", "亚洲"), "UZ": ("乌兹别克斯坦", "亚洲"),
    "JO": ("约旦", "亚洲"), "LB": ("黎巴嫩", "亚洲"), "OM": ("阿曼", "亚洲"),
    "KW": ("科威特", "亚洲"), "IQ": ("伊拉克", "亚洲"), "LK": ("斯里兰卡", "亚洲"),
    "NP": ("尼泊尔", "亚洲"), "MM": ("缅甸", "亚洲"), "KH": ("柬埔寨", "亚洲"),
    "LA": ("老挝", "亚洲"), "PG": ("巴布亚新几内亚", "大洋洲"), "FJ": ("斐济", "大洋洲"),
    "PR": ("波多黎各", "北美"), "MO": ("中国澳门", "亚洲"), "BF": ("布基纳法索", "非洲"),
    "ML": ("马里", "非洲"), "CI": ("科特迪瓦", "非洲"), "RW": ("卢旺达", "非洲"),
    "GM": ("冈比亚", "非洲"), "CD": ("刚果(金)", "非洲"), "GA": ("加蓬", "非洲"),
}

SMALL_COUNTRIES = {"SG", "CH", "NL", "BE", "IL", "TW", "HK", "DK", "AT", "IS", "LU", "CY", "MT", "QA", "AE", "IE", "KR"}

MVP_FIELDS = [
    {
        "index": "01",
        "slug": "ai-ml",
        "name_zh": "人工智能与机器学习",
        "name_en": "Artificial Intelligence & Machine Learning",
        "domain_zh": "计算机与智能",
        "accent": "#6CE0A6",
        "is_gold": False,
        "topic_filter": "primary_topic.subfield.id:subfields/1702",
        "venues": GLOBAL_FLAGSHIPS + [
            "S4363606243",  # NeurIPS
            "S4306419644",  # ICML
            "S4210176548",  # CVPR
            "S118988714",   # JMLR
            "S199944782",   # IEEE TPAMI
        ],
        "venues_label": "Nature/Science/PNAS + NeurIPS/ICML/CVPR/JMLR/TPAMI",
        "milestones": [
            {"year": "1956", "text": "达特茅斯会议确立人工智能学科（美）"},
            {"year": "1986", "text": "反向传播算法奠定神经网络训练基础（英/美）"},
            {"year": "2012", "text": "AlexNet 引爆深度学习与 GPU 算力革命（加）"},
            {"year": "2017", "text": "Transformer 架构催生现代大语言模型时代（美）"},
        ],
        "narrative": "挤干普通论文水分、回归顶刊顶会与 75 年历史跨度后，美国（高校 + Google/Meta/OpenAI 等企业实验室）在底层范式上的统治力一览无余；中国、英国、加拿大、德国构成核心追赶梯队。",
        "image_motif": "neural",
        "image_caption": "Transformer 自注意力与深度神经网络拓扑示意",
        "image_credit": "Procedural SVG Illustration · CC0",
    },
    {
        "index": "24",
        "slug": "photolithography",
        "name_zh": "光刻机与芯片制造",
        "name_en": "Photolithography & Fab Technology",
        "domain_zh": "半导体与电子",
        "accent": "#F48FB1",
        "is_gold": True,
        "topic_filter": "primary_topic.id:T11338",
        "venues": GLOBAL_FLAGSHIPS + [
            "S4210169477",  # JVST B
            "S14676311",    # IEEE Trans. Semiconductor Manufacturing
            "S19887683",    # IEEE Electron Device Letters
        ],
        "venues_label": "Nature/Science/PNAS + JVST B/IEEE TSM/IEEE EDL",
        "milestones": [
            {"year": "1959", "text": "平面光刻工艺发明，开启集成电路量产（美）"},
            {"year": "1984", "text": "ASML 成立，逐步整合欧洲精密光学供应链（荷/德）"},
            {"year": "2002", "text": "浸没式光刻突破波长极限，延续摩尔定律（台/美/荷）"},
            {"year": "2019", "text": "13.5nm 极紫外 EUV 正式投入 7nm 以下量产（荷/美/日）"},
        ],
        "narrative": "全球供应链壁垒最高的单点精密赛道。学术端由美国、日本、德国与荷兰奠基，产业端则浓缩为荷兰 ASML、德国蔡司光学、美国光源与日本光刻胶的极限协作。",
        "image_motif": "litho",
        "image_caption": "13.5nm 极紫外光刻多层反射镜与晶圆曝光示意",
        "image_credit": "Procedural SVG Illustration · CC0",
    },
    {
        "index": "34",
        "slug": "nuclear-fusion",
        "name_zh": "可控核聚变",
        "name_en": "Nuclear Fusion Energy",
        "domain_zh": "能源与核能",
        "accent": "#A67CE0",
        "is_gold": True,
        "topic_filter": "primary_topic.id:T10592",
        "venues": GLOBAL_FLAGSHIPS + [
            "S133992056",   # Nuclear Fusion
            "S24807848",    # Physical Review Letters
            "S66354037",    # Physics of Plasmas
        ],
        "venues_label": "Nature/Science/PNAS + Nuclear Fusion/PRL/Physics of Plasmas",
        "milestones": [
            {"year": "1958", "text": "苏联建成 T-1 托卡马克，确立磁约束主流路线（苏/俄）"},
            {"year": "1991", "text": "欧洲 JET 首次实现可控氘氚聚变能量输出（欧/英）"},
            {"year": "2007", "text": "多国联合启动 ITER 国际热核聚变实验堆（法/多国）"},
            {"year": "2022", "text": "美国 NIF 首次实现激光惯性约束净能量增益 Q>1（美）"},
        ],
        "narrative": "跨越七十年的“人造太阳”耐力赛。与商业科技截然不同，核聚变极度依赖国家级大科学装置与跨国合作，美、德、日、英、法、中、俄的科研设施与政府实验室占绝对主导。",
        "image_motif": "fusion",
        "image_caption": "托卡马克环形磁场与高温等离子体约束结构示意",
        "image_credit": "Procedural SVG Illustration · CC0",
    },
    {
        "index": "36",
        "slug": "geothermal",
        "name_zh": "地热能技术",
        "name_en": "Geothermal Energy Systems",
        "domain_zh": "能源与环境",
        "accent": "#E86357",
        "is_gold": True,
        "topic_filter": "primary_topic.id:T11225",
        "venues": GLOBAL_FLAGSHIPS + [
            "S68581467",    # Geothermics
            "S4210228715",  # JGR Solid Earth
            "S2764528046",  # Nature Energy
        ],
        "venues_label": "Nature/Science/Nature Energy + Geothermics/JGR Solid Earth",
        "milestones": [
            {"year": "1904", "text": "意大利拉德雷洛建成人类首座地热发电站（意）"},
            {"year": "1958", "text": "新西兰怀拉基闪蒸地热电站引领大规模商用（新）"},
            {"year": "1974", "text": "美国芬顿山首次验证干热岩增强型地热 EGS（美）"},
            {"year": "2009", "text": "冰岛深钻项目 IDDP 触及超临界岩浆地热层（冰）"},
        ],
        "narrative": "最受板块构造与火山带重塑格局的能源赛道。在 75 年顶级地热文献中，意大利、新西兰、冰岛、日本、瑞士与德国凭借长期工程实践，展现出远超人口体量的技术积淀。",
        "image_motif": "geothermal",
        "image_caption": "深层干热岩闭环注水换热与地热梯度剖面示意",
        "image_credit": "Procedural SVG Illustration · CC0",
    },
    {
        "index": "53",
        "slug": "tropical-parasitology",
        "name_zh": "热带医学与寄生虫学",
        "name_en": "Tropical Medicine & Parasitology",
        "domain_zh": "生命科学与医药",
        "accent": "#64C46A",
        "is_gold": True,
        "topic_filter": "primary_topic.subfield.id:subfields/2405",
        "venues": GLOBAL_FLAGSHIPS + [
            "S23772524",    # The Lancet Infectious Diseases
            "S46544255",    # PLOS Neglected Tropical Diseases
            "S182404557",   # Trends in Parasitology
        ],
        "venues_label": "Nature/Science/Cell/Lancet/NEJM + Lancet ID/PLOS NTD",
        "milestones": [
            {"year": "1972", "text": "屠呦呦团队发现青蒿素，拯救数百万疟疾患者（中）"},
            {"year": "1975", "text": "伊维菌素发现并彻底改变河盲症与丝虫病防治（日/美）"},
            {"year": "2002", "text": "恶性疟原虫全基因组测序完成，开启分子靶点时代（英/美）"},
            {"year": "2021", "text": "WHO 批准人类首款疟疾疫苗 RTS,S 规模接种（英/非）"},
        ],
        "narrative": "最具全球南北协同特征的生命科学版图。美、英、瑞士的顶刊医学网络与巴西、肯尼亚、泰国、印度、南非等热带一线研究中心长期深度联动，直接改写数十亿人的生存预期。",
        "image_motif": "tropical",
        "image_caption": "寄生虫生命周期与热带媒介传染病分子靶点示意",
        "image_credit": "Procedural SVG Illustration · CC0",
    },
]


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def query_group_by(full_filter: str, group_by: str) -> tuple[int, list[dict]]:
    params = urllib.parse.urlencode({
        "filter": full_filter,
        "group_by": group_by,
        "per-page": 200,
    })
    url = f"{BASE_URL}/works?{params}"
    data = fetch_json(url)
    total = data.get("meta", {}).get("count", 0)
    groups = data.get("group_by", [])
    time.sleep(0.15)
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
    pos = sorted([v for v in values if v > 0])
    if not pos:
        return [(1, 1)]
    mx = pos[-1]
    if mx <= 6:
        return [(1, max(1, mx))]

    def nice_round(x: float) -> int:
        if x <= 5:
            return max(1, int(round(x)))
        if x <= 20:
            return int(round(x / 2) * 2)
        if x <= 100:
            return int(round(x / 5) * 5)
        if x <= 500:
            return int(round(x / 10) * 10)
        if x <= 2000:
            return int(round(x / 50) * 50)
        return int(round(x / 100) * 100)

    qs = [0.25, 0.50, 0.70, 0.85, 0.95]
    cuts = []
    for q in qs:
        idx = min(len(pos) - 1, int(q * (len(pos) - 1)))
        c = nice_round(pos[idx])
        if c >= mx:
            c = max(1, mx - 1)
        if not cuts or c > cuts[-1]:
            cuts.append(c)

    edges = [1] + cuts + [mx]
    bins = []
    for i in range(len(edges) - 1):
        bins.append((edges[i], edges[i + 1]))
    return bins


def fetch_global_institutions(pages: int = 3) -> list[dict]:
    pts = []
    for page in range(1, pages + 1):
        params = urllib.parse.urlencode({
            "sort": "cited_by_count:desc",
            "per-page": 200,
            "page": page,
            "select": "id,display_name,country_code,type,works_count,cited_by_count,geo",
        })
        data = fetch_json(f"{BASE_URL}/institutions?{params}")
        for inst in data.get("results", []):
            geo = inst.get("geo") or {}
            lat, lon = geo.get("latitude"), geo.get("longitude")
            if lat is not None and lon is not None:
                pts.append({
                    "name": inst.get("display_name"),
                    "cc": inst.get("country_code"),
                    "lat": round(lat, 3),
                    "lon": round(lon, 3),
                    "w": inst.get("cited_by_count", 0),
                })
        time.sleep(0.15)
    return pts


def main():
    # Global flagship baseline (Nature/Science/Cell/PNAS/Lancet/NEJM 1950-2024, cited > 20)
    flagship_str = "|".join(GLOBAL_FLAGSHIPS)
    global_filter = f"{COMMON_BASE_FILTER},primary_location.source.id:{flagship_str}"
    print("Fetching 1950-2024 global 6-flagship baseline (cited > 20)...")
    global_total, global_countries = query_group_by(global_filter, "authorships.countries")
    global_country_count = sum(1 for g in global_countries if g.get("key") and g.get("count", 0) > 0)
    print(f"  Global 6-flagship time-tested works: {global_total:,} across {global_country_count} countries")

    print("Fetching top 600 global research institutions for intro glow map...")
    intro_points = fetch_global_institutions(pages=3)
    print(f"  Fetched {len(intro_points)} geocoded institutions")

    fields_out = []
    for cfg in MVP_FIELDS:
        venue_str = "|".join(cfg["venues"])
        field_filter = f"{COMMON_BASE_FILTER},{cfg['topic_filter']},primary_location.source.id:{venue_str}"
        print(f"Fetching [{cfg['index']}] {cfg['name_zh']} (1950-2024 Elite Venues, cited > 20)...")
        total, country_groups = query_group_by(field_filter, "authorships.countries")
        _, type_groups = query_group_by(field_filter, "authorships.institutions.type")
        _, inst_groups = query_group_by(field_filter, "authorships.institutions.id")

        countries = {}
        country_list = []
        continents = {"欧洲": 0, "亚洲": 0, "北美": 0, "南美": 0, "非洲": 0, "大洋洲": 0}
        country_sum = 0

        for g in country_groups:
            raw_key = g.get("key") or ""
            cc = raw_key.split("/")[-1].upper()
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
            if x["cc"] in SMALL_COUNTRIES and x["count"] >= max(3, country_list[0]["count"] * 0.012)
        ][:4]

        top_institutions = []
        for g in inst_groups[:6]:
            name = g.get("key_display_name") or ""
            cnt = g.get("count", 0)
            if name and cnt > 0:
                top_institutions.append({"name": name, "count": cnt})

        inst_types = normalize_inst_types(type_groups)
        bins = compute_dynamic_bins(list(countries.values()))
        major_players = sum(1 for x in country_list if x["share"] >= 1.0)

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
            "milestones": cfg["milestones"],
            "narrative": cfg["narrative"],
            "image_motif": cfg["image_motif"],
            "image_caption": cfg["image_caption"],
            "image_credit": cfg["image_credit"],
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
        top3_str = ", ".join(f"{x['name_zh']} {x['share']}%" for x in top5[:3])
        inst1 = top_institutions[0]["name"] if top_institutions else "—"
        print(f"  -> {total:,} works, {len(country_list)} countries | Top3: {top3_str} | #1 Inst: {inst1}")

    out_path = Path(__file__).resolve().parent.parent / "web" / "data" / "mvp_data.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "meta": {
            "source": "OpenAlex (CC0)",
            "snapshot_date": "2026-11",
            "window": "1950–2024",
            "definition": "75 年顶级期刊/顶会白名单 × 时间检验引用门槛（>20 次被引）",
            "global_total_works": global_total,
            "global_country_count": global_country_count,
            "planned_fields": 60,
            "mvp_fields": len(fields_out),
        },
        "intro_points": intro_points,
        "fields": fields_out,
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved anti-inflation V2 MVP dataset to {out_path}")


if __name__ == "__main__":
    main()
