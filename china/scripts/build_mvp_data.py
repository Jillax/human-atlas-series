#!/usr/bin/env python3
"""
Build MVP dataset for 《中国各产业版图分布图谱》:
- Full 8-sector x 48-industry national master catalog (covering primary, secondary & tertiary sectors)
- Detailed provincial distribution, 7-region breakdown, KPIs, milestones, industrial hubs & leading firms
  for 8 flagship industries (1 representative from each of the 8 sectors) for rapid visual review.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "web", "data")
os.makedirs(DATA_DIR, exist_ok=True)

# 8 National Industry Sectors — "One Sector, One Signature Hue"
SECTORS = [
    ("农林牧渔与大国粮仓", "#76CC5C"),
    ("能源底座与战略矿产", "#F0B94B"),
    ("基础工业与新材料", "#F483AD"),
    ("装备制造与大国重器", "#FF8A65"),
    ("立体交通与空天海洋", "#45D0E6"),
    ("电子信息与数字智能", "#5B9CF6"),
    ("轻工消费与医药健康", "#A67CE0"),
    ("金融物流与现代服务", "#4EE0B0"),
]

# 34 Provincial-level administrative divisions
PROVINCE_META = {
    "BJ": ("110000", "北京", "京", "华北"),
    "TJ": ("120000", "天津", "津", "华北"),
    "HE": ("130000", "河北", "冀", "华北"),
    "SX": ("140000", "山西", "晋", "华北"),
    "NM": ("150000", "内蒙古", "蒙", "华北"),
    "LN": ("210000", "辽宁", "辽", "东北"),
    "JL": ("220000", "吉林", "吉", "东北"),
    "HL": ("230000", "黑龙江", "黑", "东北"),
    "SH": ("310000", "上海", "沪", "华东"),
    "JS": ("320000", "江苏", "苏", "华东"),
    "ZJ": ("330000", "浙江", "浙", "华东"),
    "AH": ("340000", "安徽", "皖", "华东"),
    "FJ": ("350000", "福建", "闽", "华东"),
    "JX": ("360000", "江西", "赣", "华东"),
    "SD": ("370000", "山东", "鲁", "华东"),
    "HA": ("410000", "河南", "豫", "华中"),
    "HB": ("420000", "湖北", "鄂", "华中"),
    "HN": ("430000", "湖南", "湘", "华中"),
    "GD": ("440000", "广东", "粤", "华南"),
    "GX": ("450000", "广西", "桂", "华南"),
    "HI": ("460000", "海南", "琼", "华南"),
    "CQ": ("500000", "重庆", "渝", "西南"),
    "SC": ("510000", "四川", "川", "西南"),
    "GZ": ("520000", "贵州", "贵", "西南"),
    "YN": ("530000", "云南", "云", "西南"),
    "XZ": ("540000", "西藏", "藏", "西南"),
    "SN": ("610000", "陕西", "陕", "西北"),
    "GS": ("620000", "甘肃", "甘", "西北"),
    "QH": ("630000", "青海", "青", "西北"),
    "NX": ("640000", "宁夏", "宁", "西北"),
    "XJ": ("650000", "新疆", "新", "西北"),
    "TW": ("710000", "台湾", "台", "华东"),
    "HK": ("810000", "香港", "港", "华南"),
    "MO": ("820000", "澳门", "澳", "华南"),
}

# Full 48-Industry National Catalog (8 Sectors x 6 Industries)
ALL_48_CATALOG = [
    # Ⅰ. 农林牧渔与大国粮仓 (01-06)
    {"idx": "01", "slug": "grain-seeds", "zh": "粮食主产与种业", "sector": "农林牧渔与大国粮仓", "gold": True},
    {"idx": "02", "slug": "vegetables-fruits", "zh": "蔬菜瓜果与设施农业", "sector": "农林牧渔与大国粮仓", "gold": False},
    {"idx": "03", "slug": "livestock-dairy", "zh": "畜牧养殖与肉蛋奶", "sector": "农林牧渔与大国粮仓", "gold": False},
    {"idx": "04", "slug": "marine-fishery", "zh": "海洋渔业与水产养殖", "sector": "农林牧渔与大国粮仓", "gold": False},
    {"idx": "05", "slug": "tea-cash-crops", "zh": "茶叶棉糖与特色农业", "sector": "农林牧渔与大国粮仓", "gold": False},
    {"idx": "06", "slug": "forestry-bamboo", "zh": "现代林业与竹木加工", "sector": "农林牧渔与大国粮仓", "gold": False},
    # Ⅱ. 能源底座与战略矿产 (07-12)
    {"idx": "07", "slug": "coal-energy", "zh": "煤炭开采与现代煤化工", "sector": "能源底座与战略矿产", "gold": True},
    {"idx": "08", "slug": "oil-gas", "zh": "油气开采与炼化基地", "sector": "能源底座与战略矿产", "gold": False},
    {"idx": "09", "slug": "rare-earth-minerals", "zh": "稀土与战略有色金属", "sector": "能源底座与战略矿产", "gold": True},
    {"idx": "10", "slug": "hydropower", "zh": "水力发电与西电东送", "sector": "能源底座与战略矿产", "gold": False},
    {"idx": "11", "slug": "solar-wind", "zh": "光伏制造与风电装备", "sector": "能源底座与战略矿产", "gold": True},
    {"idx": "12", "slug": "nuclear-uhv", "zh": "核电运营与特高压电网", "sector": "能源底座与战略矿产", "gold": False},
    # Ⅲ. 基础工业与新材料 (13-18)
    {"idx": "13", "slug": "steel-special", "zh": "钢铁冶炼与特种钢材", "sector": "基础工业与新材料", "gold": False},
    {"idx": "14", "slug": "petrochem-fine", "zh": "石油化工与精细化工", "sector": "基础工业与新材料", "gold": False},
    {"idx": "15", "slug": "cement-glass", "zh": "水泥玻璃与绿色建材", "sector": "基础工业与新材料", "gold": False},
    {"idx": "16", "slug": "lithium-battery", "zh": "动力与储能锂电池", "sector": "基础工业与新材料", "gold": True},
    {"idx": "17", "slug": "advanced-materials", "zh": "化工新材料与碳纤维", "sector": "基础工业与新材料", "gold": False},
    {"idx": "18", "slug": "aluminum-copper", "zh": "铜铝冶炼与轻量化合金", "sector": "基础工业与新材料", "gold": False},
    # Ⅳ. 装备制造与大国重器 (19-24)
    {"idx": "19", "slug": "cnc-machine-tools", "zh": "工业母机与数控机床", "sector": "装备制造与大国重器", "gold": False},
    {"idx": "20", "slug": "construction-machinery", "zh": "工程机械与矿山装备", "sector": "装备制造与大国重器", "gold": True},
    {"idx": "21", "slug": "industrial-robotics", "zh": "工业机器人与智能产线", "sector": "装备制造与大国重器", "gold": False},
    {"idx": "22", "slug": "power-turbines", "zh": "发电装备与重型燃机", "sector": "装备制造与大国重器", "gold": False},
    {"idx": "23", "slug": "medical-devices", "zh": "医疗器械与高端影像", "sector": "装备制造与大国重器", "gold": False},
    {"idx": "24", "slug": "instruments-sensors", "zh": "仪器仪表与工业传感器", "sector": "装备制造与大国重器", "gold": False},
    # Ⅴ. 立体交通与空天海洋 (25-30)
    {"idx": "25", "slug": "nev-auto", "zh": "新能源汽车与整车制造", "sector": "立体交通与空天海洋", "gold": True},
    {"idx": "26", "slug": "high-speed-rail", "zh": "轨道交通与高铁装备", "sector": "立体交通与空天海洋", "gold": False},
    {"idx": "27", "slug": "shipbuilding-marine", "zh": "船舶制造与海洋工程", "sector": "立体交通与空天海洋", "gold": True},
    {"idx": "28", "slug": "aviation-c919", "zh": "航空制造与民用大飞机", "sector": "立体交通与空天海洋", "gold": False},
    {"idx": "29", "slug": "commercial-space", "zh": "商业航天与卫星应用", "sector": "立体交通与空天海洋", "gold": False},
    {"idx": "30", "slug": "uav-low-altitude", "zh": "无人机与低空经济", "sector": "立体交通与空天海洋", "gold": False},
    # Ⅵ. 电子信息与数字智能 (31-36)
    {"idx": "31", "slug": "semiconductors", "zh": "集成电路与半导体全链", "sector": "电子信息与数字智能", "gold": True},
    {"idx": "32", "slug": "display-opto", "zh": "新型显示与光学光电", "sector": "电子信息与数字智能", "gold": False},
    {"idx": "33", "slug": "consumer-electronics", "zh": "消费电子与智能终端", "sector": "电子信息与数字智能", "gold": False},
    {"idx": "34", "slug": "telecom-compute", "zh": "通信设备与算力网络", "sector": "电子信息与数字智能", "gold": False},
    {"idx": "35", "slug": "ai-software", "zh": "人工智能与大模型软件", "sector": "电子信息与数字智能", "gold": True},
    {"idx": "36", "slug": "ecommerce-platforms", "zh": "互联网平台与跨境电商", "sector": "电子信息与数字智能", "gold": False},
    # Ⅶ. 轻工消费与医药健康 (37-42)
    {"idx": "37", "slug": "textile-apparel", "zh": "纺织服装与化纤印染", "sector": "轻工消费与医药健康", "gold": False},
    {"idx": "38", "slug": "smart-appliances", "zh": "智能家电与厨卫家居", "sector": "轻工消费与医药健康", "gold": True},
    {"idx": "39", "slug": "food-baijiu", "zh": "食品饮料与名优白酒", "sector": "轻工消费与医药健康", "gold": False},
    {"idx": "40", "slug": "biopharma", "zh": "生物医药与创新药研发", "sector": "轻工消费与医药健康", "gold": False},
    {"idx": "41", "slug": "tcm-health", "zh": "中医药与大健康产业", "sector": "轻工消费与医药健康", "gold": False},
    {"idx": "42", "slug": "jewelry-toys", "zh": "珠宝钟表与潮玩文创", "sector": "轻工消费与医药健康", "gold": False},
    # Ⅷ. 金融物流与现代服务 (43-48)
    {"idx": "43", "slug": "finance-capital", "zh": "金融中心与资本市场", "sector": "金融物流与现代服务", "gold": True},
    {"idx": "44", "slug": "ports-shipping", "zh": "港口航运与国际贸易", "sector": "金融物流与现代服务", "gold": False},
    {"idx": "45", "slug": "express-logistics", "zh": "快递物流与供应链枢纽", "sector": "金融物流与现代服务", "gold": False},
    {"idx": "46", "slug": "mega-infrastructure", "zh": "建筑工程与超级基建", "sector": "金融物流与现代服务", "gold": False},
    {"idx": "47", "slug": "culture-tourism", "zh": "文化旅游与演艺会展", "sector": "金融物流与现代服务", "gold": False},
    {"idx": "48", "slug": "film-gaming", "zh": "影视动漫与数字游戏", "sector": "金融物流与现代服务", "gold": False},
]

# 8 MVP Flagship Industries (1 per sector) with realistic 2024-2025 provincial distributions
MVP_SPECS = [
    {
        "index": "01",
        "slug": "grain-seeds",
        "name_zh": "粮食主产与种业",
        "name_en": "Grain Production & Modern Seed Industry",
        "domain_zh": "农林牧渔与大国粮仓",
        "accent": "#76CC5C",
        "is_gold": True,
        "image_motif": "agri",
        "image_caption": "东北黑土与黄淮海平原构筑 1.4 万亿斤粮食安全底盘",
        "pattern_key": "north-belt",
        "pattern_label": "东北+黄淮双粮仓",
        "metric_label": "全国粮食总产量省级占比 (2024 国家统计局)",
        "scale_kpi": {"label": "全国粮食总产", "value": 7.065, "unit": "亿吨", "is_float": True, "decimals": 2, "sub": "2024 首次突破 1.4 万亿斤"},
        "global_kpi": {"label": "全球产量占比", "value": 24.5, "unit": "%", "is_float": True, "decimals": 1, "sub": "谷物产量稳居世界第一"},
        "chain_summary": {
            "title": "国家粮食安全格局 · 北粮南运与南繁育种协同",
            "meta": "13 个粮食主产省贡献全国 78% 产量",
            "row1_label": "核心产粮带",
            "row1_items": ["东北黑土带 22.8%", "黄淮海平原 25.4%", "长江中下游 18.2%"],
            "row2_label": "育种与加工",
            "row2_items": ["海南南繁硅谷", "黑龙江绿色粮仓", "河南食品加工集群"],
        },
        "narrative": "中国粮食版图呈现鲜明的「东北黑土+黄淮海平原」双核格局：黑龙江连续 15 年稳居全国产粮第一大省，河南、山东、安徽、吉林紧随其后；13 个主产省撑起全国近八成口粮，并形成「北粮南运」的宏大供应链。",
        "milestones": [
            {"year": "1973", "text": "袁隆平团队成功育成籼型杂交水稻，开启单产跃升时代"},
            {"year": "1978", "text": "安徽凤阳小岗村开启家庭联产承包责任制，释放农业生产力"},
            {"year": "2006", "text": "全国全面取消农业税，并确立 18 亿亩耕地保护红线"},
            {"year": "2012", "text": "全国粮食产量实现「九连增」，农机综合机械化率突破 57%"},
            {"year": "2021", "text": "《种业振兴行动方案》启动，海南三亚「南繁硅谷」加速成型"},
            {"year": "2024", "text": "全国粮食总产量达 14130 亿斤（7.065 亿吨），迈上新台阶"},
        ],
        "provinces": {
            "HL": 11.3, "HA": 9.5, "SD": 8.1, "AH": 5.9, "JL": 6.0, "NM": 5.8,
            "HE": 5.5, "JS": 5.4, "SC": 5.1, "HN": 4.4, "HB": 3.9, "LN": 3.5,
            "XJ": 3.3, "JX": 3.1, "YN": 2.8, "GX": 2.0, "SN": 1.9, "SX": 2.1,
            "GD": 1.9, "GS": 1.8, "GZ": 1.6, "CQ": 1.6, "ZJ": 0.9, "FJ": 0.7,
            "NX": 0.5, "TJ": 0.4, "QH": 0.2, "XZ": 0.2, "HI": 0.2, "SH": 0.1,
            "BJ": 0.1, "TW": 0.2,
        },
        "hubs": [
            "建三江 · 东方第一大粮仓 (黑)",
            "三亚 · 南繁育种硅谷 (琼)",
            "周口 / 驻马店 · 中原粮仓 (豫)",
            "寿光 / 德州 · 现代农业高地 (鲁)",
            "杨凌 · 国家农业高新示范区 (陕)",
            "长春 / 公主岭 · 黄金玉米带 (吉)",
            "亳州 / 阜阳 · 皖北商品粮基地 (皖)",
            "通辽 / 呼伦贝尔 · 蒙东粮仓 (蒙)",
        ],
        "giants": [
            "中粮集团 COFCO (京)",
            "北大荒农垦集团 (黑)",
            "先正达中国 / 中国种子 (京)",
            "隆平高科 (湘)",
            "牧原 / 双汇粮油食品链 (豫)",
            "益海嘉里金龙鱼 (沪)",
            "大北农集团 (京)",
            "登海种业 (鲁)",
        ],
    },
    {
        "index": "07",
        "slug": "coal-energy",
        "name_zh": "煤炭开采与现代煤化工",
        "name_en": "Coal Mining & Modern Coal-to-Chemicals",
        "domain_zh": "能源底座与战略矿产",
        "accent": "#F0B94B",
        "is_gold": True,
        "image_motif": "energy",
        "image_caption": "晋陕蒙新四省区贡献全国 82% 原煤产量，筑牢国家能源压舱石",
        "pattern_key": "west-core",
        "pattern_label": "晋陕蒙新四核集中",
        "metric_label": "全国原煤产量与煤化工产能省级占比 (2024)",
        "scale_kpi": {"label": "全国原煤产量", "value": 47.6, "unit": "亿吨", "is_float": True, "decimals": 1, "sub": "2024 创历史新高"},
        "global_kpi": {"label": "全球产量占比", "value": 51.8, "unit": "%", "is_float": True, "decimals": 1, "sub": "现代煤化工技术全球领先"},
        "chain_summary": {
            "title": "西煤东运与煤基新材料 · 从燃料走向高端化工原料",
            "meta": "晋陕蒙新四省区合计占比超 82%",
            "row1_label": "核心保供基地",
            "row1_items": ["内蒙古 27.2%", "山西 26.8%", "陕西 16.4%"],
            "row2_label": "外运与转化",
            "row2_items": ["大秦/浩吉铁路动脉", "鄂尔多斯/榆林煤化工", "新疆准东能源基地"],
        },
        "narrative": "中国煤炭版图高度向「晋陕蒙新」能源金三角集中：内蒙古与山西双雄并立各占全国四分之一以上，陕西榆林与新疆准东/哈密增速领跑；产业正从粗放采掘向煤制烯烃、煤制油与井下 5G 无人采矿全面跃迁。",
        "milestones": [
            {"year": "1953", "text": "大同、抚顺、开滦等大型煤矿扩建，奠定新中国工业能源底座"},
            {"year": "1988", "text": "大秦铁路一期通车，中国首条重载「西煤东运」大动脉贯通"},
            {"year": "2008", "text": "神华鄂尔多斯百万吨级煤直接液化示范工程一次试车成功"},
            {"year": "2016", "text": "煤炭供给侧改革深入推进，落后产能出清、产能向晋陕蒙集中"},
            {"year": "2019", "text": "浩吉铁路全线开通，打通蒙陕甘宁直达华中的北煤南运通道"},
            {"year": "2024", "text": "新疆原煤产量突破 5.4 亿吨，「疆煤外运」与绿色煤化工提速"},
        ],
        "provinces": {
            "NM": 27.2, "SX": 26.8, "SN": 16.4, "XJ": 11.4, "GZ": 3.5, "SD": 1.9,
            "AH": 2.3, "HA": 2.1, "NX": 2.1, "GS": 1.4, "YN": 1.4, "HE": 0.9,
            "HL": 1.1, "LN": 0.6, "SC": 0.5, "JS": 0.2, "QH": 0.2,
        },
        "hubs": [
            "鄂尔多斯 · 中国煤炭与煤化工之都 (蒙)",
            "榆林 · 国家级高端能源化工基地 (陕)",
            "大同 / 朔州 · 晋北亿吨级煤电基地 (晋)",
            "准东 / 哈密 · 疆煤外运核心区 (新)",
            "宁东 · 国家现代煤化工示范基地 (宁)",
            "六盘水 · 江南煤都 (贵)",
            "淮南 / 淮北 · 华东重要能源基地 (皖)",
            "济宁 / 兖州 · 鲁西南煤炭重镇 (鲁)",
        ],
        "giants": [
            "国家能源集团 CHN Energy (京)",
            "晋能控股集团 (晋)",
            "山东能源集团 (鲁)",
            "中煤能源集团 (京)",
            "陕煤集团 (陕)",
            "宝丰能源 (宁)",
            "淮河能源 / 淮北矿业 (皖)",
            "伊泰集团 (蒙)",
        ],
    },
    {
        "index": "16",
        "slug": "lithium-battery",
        "name_zh": "动力与储能锂电池",
        "name_en": "Power & Energy Storage Lithium Batteries",
        "domain_zh": "基础工业与新材料",
        "accent": "#F483AD",
        "is_gold": True,
        "image_motif": "materials",
        "image_caption": "福建宁德、江苏常州、广东惠深、四川宜宾构成全球动力电池心脏",
        "pattern_key": "multi-hub",
        "pattern_label": "闽苏粤川四强鼎立",
        "metric_label": "全国动力+储能锂电池产量省级占比 (2024)",
        "scale_kpi": {"label": "全国锂电产量", "value": 1170, "unit": "GWh", "is_float": False, "decimals": 0, "sub": "2024 同比劲增 24%"},
        "global_kpi": {"label": "全球市场份额", "value": 74.2, "unit": "%", "is_float": True, "decimals": 1, "sub": "全球前十中国占 6 席"},
        "chain_summary": {
            "title": "全产业链闭环 · 西部锂矿资源 × 东部电芯智造",
            "meta": "四大核心省贡献全国超 68% 电芯产能",
            "row1_label": "电芯制造高地",
            "row1_items": ["江苏 21.5%", "福建 18.8%", "广东 16.4%"],
            "row2_label": "上游资源与材料",
            "row2_items": ["川/青/赣 锂矿盐湖", "湘/苏/粤 正负极隔膜", "宜宾/常州 动力电池之都"],
        },
        "narrative": "中国锂电池产业已形成「东部智造+西部资源」的超级闭环：江苏常州与福建宁德双翼齐飞，广东依托比亚迪与亿纬锂能坐镇华南，四川宜宾与江西宜春则凭借水电绿能和锂矿资源迅速崛起为内陆新极。",
        "milestones": [
            {"year": "1995", "text": "比亚迪在深圳创立，开启中国自主锂离子电池规模化制造"},
            {"year": "2011", "text": "宁德时代在福建宁德成立，切入宝马动力电池供应链"},
            {"year": "2017", "text": "中国动力电池出货量跃居全球第一，磷酸铁锂路线开启逆袭"},
            {"year": "2020", "text": "刀片电池与 CTP 无模组技术问世，重塑全球电池安全与成本曲线"},
            {"year": "2023", "text": "全国锂电池总产量逼近 1000 GWh，储能电池成为第二增长曲线"},
            {"year": "2024", "text": "神行超充与固态电池加速中试，中国企业主导全球 74% 市场份额"},
        ],
        "provinces": {
            "JS": 21.5, "FJ": 18.8, "GD": 16.4, "SC": 11.8, "AH": 6.2, "HB": 5.4,
            "JX": 4.8, "ZJ": 4.2, "HN": 3.1, "SD": 2.4, "CQ": 1.8, "SH": 1.2,
            "QH": 1.0, "GX": 0.7, "GZ": 0.7,
        },
        "hubs": [
            "宁德 · 全球动力电池核心总部 (闽)",
            "常州 · 中国新能源之都 (苏)",
            "宜宾 · 中国动力电池之都 (川)",
            "深圳 / 惠州 · 华南锂电大本营 (粤)",
            "合肥 · 新型储能与电芯重镇 (皖)",
            "宜春 · 亚洲锂都 (赣)",
            "荆门 / 武汉 · 华中锂电集群 (鄂)",
            "长沙 / 宁乡 · 正负极材料之都 (湘)",
        ],
        "giants": [
            "宁德时代 CATL (闽)",
            "比亚迪弗迪电池 (粤)",
            "中创新航 CALB (苏)",
            "亿纬锂能 EVE (粤)",
            "国轩高科 (皖)",
            "欣旺达 / 瑞浦兰钧 (粤/浙)",
            "蜂巢能源 / 远景动力 (苏)",
            "天齐锂业 / 赣锋锂业 (川/赣)",
        ],
    },
    {
        "index": "20",
        "slug": "construction-machinery",
        "name_zh": "工程机械与矿山装备",
        "name_en": "Construction & Heavy Mining Machinery",
        "domain_zh": "装备制造与大国重器",
        "accent": "#FF8A65",
        "is_gold": True,
        "image_motif": "machinery",
        "image_caption": "湖南长沙、江苏徐州、山东临沂济宁铸就世界级工程机械集群",
        "pattern_key": "dual-core",
        "pattern_label": "湘苏双雄 · 鲁粤跟进",
        "metric_label": "全国工程机械产值与主机产能省级占比 (2024)",
        "scale_kpi": {"label": "全行业营收", "value": 9200, "unit": "亿元", "is_float": False, "decimals": 0, "sub": "产品远销 190+ 国家和地区"},
        "global_kpi": {"label": "全球50强占比", "value": 21.8, "unit": "%", "is_float": True, "decimals": 1, "sub": "混凝土/起重机/盾构机世界第一"},
        "chain_summary": {
            "title": "大国基建钢铁脊梁 · 电动化与出海双轮驱动",
            "meta": "湖南+江苏两省合计贡献全国超 51% 产值",
            "row1_label": "主机超级集群",
            "row1_items": ["湖南长沙 27.6%", "江苏徐州 24.2%", "山东济宁/临沂 14.5%"],
            "row2_label": "核心部件突破",
            "row2_items": ["恒立液压高端油缸", "铁建重工超大盾构机", "广西柳工电动装载机"],
        },
        "narrative": "工程机械是中国罕见的「中西部领跑」硬核制造赛道：湖南长沙集聚三一、中联、铁建重工等全球巨头，与江苏徐州（徐工集团）组成超级双核；山东、广西、河南在挖掘机、装载机与盾构机领域各具杀手锏。",
        "milestones": [
            {"year": "1943", "text": "徐工前身华兴铁工厂诞生，开启中国工程机械制造先河"},
            {"year": "1994", "text": "三一重工在长沙成立，打破外资对高压混凝土泵车的垄断"},
            {"year": "2008", "text": "四万亿基建浪潮推动国产挖掘机、起重机实现跨越式成长"},
            {"year": "2012", "text": "三一并购德国普茨迈斯特、徐工并购施维英，中国军团出海"},
            {"year": "2020", "text": "中国超越欧美日成为全球最大工程机械制造与出口大国"},
            {"year": "2024", "text": "电动装载机、无人矿卡与全球最大 4000 吨级履带吊批量交付"},
        ],
        "provinces": {
            "HN": 27.6, "JS": 24.2, "SD": 14.5, "GX": 6.8, "HA": 5.9, "ZJ": 5.4,
            "AH": 4.2, "FJ": 3.5, "GD": 2.6, "LN": 2.1, "SH": 1.8, "SC": 1.4,
        },
        "hubs": [
            "长沙 · 世界工程机械之都 (湘)",
            "徐州 · 中国工程机械之都 (苏)",
            "济宁 / 临沂 · 鲁南装备制造带 (鲁)",
            "柳州 · 华南装载机与电动工程车基地 (桂)",
            "郑州 · 全球最大盾构机研发基地 (豫)",
            "常州 · 核心液压件与零部件重镇 (苏)",
            "合肥 · 叉车与工业车辆之都 (皖)",
            "龙岩 / 泉州 · 东南装载机集群 (闽)",
        ],
        "giants": [
            "徐工集团 XCMG (苏)",
            "三一重工 SANY (湘)",
            "中联重科 Zoomlion (湘)",
            "铁建重工 / 中铁装备 (湘/豫)",
            "柳工集团 LiuGong (桂)",
            "山东临工 / 山推股份 (鲁)",
            "恒立液压 (苏)",
            "安徽合力 / 杭叉集团 (皖/浙)",
        ],
    },
    {
        "index": "25",
        "slug": "nev-auto",
        "name_zh": "新能源汽车与整车制造",
        "name_en": "New Energy Vehicles & Automotive Manufacturing",
        "domain_zh": "立体交通与空天海洋",
        "accent": "#45D0E6",
        "is_gold": True,
        "image_motif": "mobility",
        "image_caption": "粤皖苏渝浙领跑千万辆级新能源车时代，改写全球百年汽车版图",
        "pattern_key": "east-south",
        "pattern_label": "广东领跑 · 皖渝黑马突围",
        "metric_label": "全国新能源汽车产量省级占比 (2024 国家统计局)",
        "scale_kpi": {"label": "新能源车产量", "value": 1288.8, "unit": "万辆", "is_float": True, "decimals": 1, "sub": "2024 首次突破千万辆大关"},
        "global_kpi": {"label": "全球产量占比", "value": 68.5, "unit": "%", "is_float": True, "decimals": 1, "sub": "中国汽车出口跃居世界第一"},
        "chain_summary": {
            "title": "百年汽车格局洗牌 · 新能源重塑中国汽车版图",
            "meta": "粤/皖/苏/渝/浙/沪/陕七强贡献全国 75% 产量",
            "row1_label": "新能源第一梯队",
            "row1_items": ["广东 27.9%", "安徽 13.0%", "江苏 9.5%"],
            "row2_label": "新势力与黑马",
            "row2_items": ["合肥 蔚来/比亚迪/大众", "西安 比亚迪超级工厂", "重庆 问界/长安深蓝"],
        },
        "narrative": "电动化与智能化彻底改写了中国汽车地理版图：广东凭借比亚迪与广汽埃安稳居全国第一（占比近 28%）；安徽合肥与陕西西安凭借精准产业招商跃升为新晋顶流，重庆、江苏、上海、浙江形成高密度零部件协同圈。",
        "milestones": [
            {"year": "1956", "text": "长春一汽第一辆解放牌卡车下线，新中国汽车工业启航"},
            {"year": "2009", "text": "「十城千辆」节能与新能源汽车示范推广工程正式启动"},
            {"year": "2019", "text": "特斯拉上海超级工厂当年开工当年交付，激活本土供应链"},
            {"year": "2021", "text": "自主品牌新能源渗透率爆发，混动与纯电双线突破"},
            {"year": "2023", "text": "中国汽车出口 491 万辆超越日本，历史性登顶全球第一"},
            {"year": "2024", "text": "全国新能源汽车年产首破 1288 万辆，渗透率突破 40%"},
        ],
        "provinces": {
            "GD": 27.9, "AH": 13.0, "JS": 9.5, "SH": 9.4, "SN": 9.2, "CQ": 7.4,
            "ZJ": 6.8, "HN": 4.5, "SD": 3.1, "HB": 2.8, "GX": 2.2, "BJ": 1.6,
            "HA": 1.2, "HE": 0.6, "JL": 0.5, "TJ": 0.3,
        },
        "hubs": [
            "深圳 / 广州 · 华南新能源第一城 (粤)",
            "合肥 / 芜湖 · 皖江新能源整车集群 (皖)",
            "上海 · 高端智造与芯片软件中枢 (沪)",
            "西安 · 西北超级整车制造基地 (陕)",
            "重庆 · 西南智能网联汽车重镇 (渝)",
            "常州 / 南京 · 长三角三电零部件核心 (苏)",
            "杭州 / 宁波 · 吉利与智驾生态高地 (浙)",
            "武汉 / 长沙 · 华中汽车制造走廊 (鄂/湘)",
        ],
        "giants": [
            "比亚迪 BYD (粤)",
            "吉利控股 / 极氪 (浙)",
            "奇瑞汽车 / 蔚来 (皖)",
            "赛力斯 / 长安汽车 (渝)",
            "特斯拉上海 / 上汽智己 (沪)",
            "理想汽车 / 小米汽车 (京)",
            "小鹏汽车 / 广汽埃安 (粤)",
            "华为鸿蒙智行 / 乾崑智驾 (粤)",
        ],
    },
    {
        "index": "31",
        "slug": "semiconductors",
        "name_zh": "集成电路与半导体全链",
        "name_en": "Integrated Circuits & Semiconductor Value Chain",
        "domain_zh": "电子信息与数字智能",
        "accent": "#5B9CF6",
        "is_gold": True,
        "image_motif": "digital",
        "image_caption": "台湾新竹领跑先进制程，沪苏粤京构建大陆全栈晶圆与设计重镇",
        "pattern_key": "taiwan-yrd",
        "pattern_label": "台湾+长三角+大湾区三极",
        "metric_label": "全国集成电路产值与晶圆制造综合实力占比 (含台湾省)",
        "scale_kpi": {"label": "大陆芯片产量", "value": 4514, "unit": "亿块", "is_float": False, "decimals": 0, "sub": "2024 大陆产量同比增 22.2%"},
        "global_kpi": {"label": "先进代工占比", "value": 66.0, "unit": "%", "is_float": True, "decimals": 1, "sub": "台湾新竹占全球先进制程核心"},
        "chain_summary": {
            "title": "两岸芯片产业链互补 · 制造、封测与 IC 设计错位协同",
            "meta": "台湾省 + 长三角 + 珠三角 + 京津冀四大极核",
            "row1_label": "制造与封测",
            "row1_items": ["台湾先进代工 34.5%", "江苏封测第一省 17.8%", "上海晶圆+设备 14.6%"],
            "row2_label": "设计与装备",
            "row2_items": ["深圳/北京 IC设计双核", "武汉/合肥 存储双星", "北京北方华创/上海中微"],
        },
        "narrative": "中国集成电路版图呈现「台湾先进制程+大陆全链突围」的壮阔格局：台湾新竹坐拥台积电与联发科等世界级灯塔；大陆方面，上海张江、江苏无锡/苏州、广东深圳、北京亦庄与武汉/合肥存储基地正加速打通全栈国产化。",
        "milestones": [
            {"year": "1965", "text": "中国自主研制出第一块硅平面型数字集成电路"},
            {"year": "1987", "text": "台积电在台湾新竹创立，开创全球纯晶圆代工（Foundry）模式"},
            {"year": "2000", "text": "中芯国际在上海张江奠基，开启大陆先进晶圆代工之路"},
            {"year": "2014", "text": "国家集成电路产业投资基金（大基金）成立，全链投资提速"},
            {"year": "2019", "text": "长江存储 Xtacking 3D NAND 与合肥长鑫 DRAM 量产突破"},
            {"year": "2024", "text": "国产刻蚀/薄膜设备全面导入产线，大陆芯片年产突破 4500 亿块"},
        ],
        "provinces": {
            "TW": 34.5, "JS": 17.8, "SH": 14.6, "GD": 13.2, "BJ": 6.8, "ZJ": 3.6,
            "HB": 2.9, "AH": 2.4, "SC": 1.6, "SN": 1.4, "FJ": 0.6, "TJ": 0.4, "SD": 0.2,
        },
        "hubs": [
            "新竹 / 台南 · 全球先进制程心脏 (台)",
            "上海张江 · 大陆晶圆制造与设备中枢 (沪)",
            "无锡 / 苏州 · 国家微电子与封测基地 (苏)",
            "深圳 · 中国第一 IC 设计重镇 (粤)",
            "北京亦庄 / 海淀 · 设备与 AI 芯片高地 (京)",
            "武汉光谷 · 国家三维闪存存储器基地 (鄂)",
            "合肥 · DRAM 存储与显示驱动集群 (皖)",
            "西安 / 成都 · 西部存储与封测重镇 (陕/川)",
        ],
        "giants": [
            "台积电 TSMC / 联发科 (台)",
            "中芯国际 SMIC / 华虹 (沪)",
            "华为海思 HiSilicon (粤)",
            "北方华创 / 中微公司 (京/沪)",
            "长电科技 / 通富微电 (苏)",
            "长江存储 / 长鑫存储 (鄂/皖)",
            "寒武纪 / 海光信息 (京/津)",
            "韦尔股份 / 兆易创新 (沪/京)",
        ],
    },
    {
        "index": "38",
        "slug": "smart-appliances",
        "name_zh": "智能家电与厨卫家居",
        "name_en": "Smart Home Appliances & Intelligent Living",
        "domain_zh": "轻工消费与医药健康",
        "accent": "#A67CE0",
        "is_gold": True,
        "image_motif": "consumer",
        "image_caption": "粤鲁浙皖苏撑起全球 60% 以上大家电产能，佛山顺德与青岛双雄闪耀",
        "pattern_key": "south-lead",
        "pattern_label": "广东领衔 · 鲁浙皖齐飞",
        "metric_label": "全国白电/黑电/小家电产值省级占比 (2024)",
        "scale_kpi": {"label": "行业主营收入", "value": 1.95, "unit": "万亿元", "is_float": True, "decimals": 2, "sub": "2024 出口突破千亿美元"},
        "global_kpi": {"label": "全球产能占比", "value": 62.5, "unit": "%", "is_float": True, "decimals": 1, "sub": "空调/冰箱/彩电产量全球第一"},
        "chain_summary": {
            "title": "全球家电制造中心 · 从代工出口到高端智能出海",
            "meta": "粤/鲁/浙/皖/苏五省合计占全国 84% 以上",
            "row1_label": "白电超级基地",
            "row1_items": ["广东 36.8%", "山东 16.5%", "安徽 12.8%"],
            "row2_label": "小家电与智能清洁",
            "row2_items": ["佛山顺德 全品类之都", "宁波慈溪 小家电王国", "苏州/深圳 扫地机双核"],
        },
        "narrative": "智能家电是中国全球竞争力最强的消费制造名片：广东佛山顺德、珠海与深圳坐拥美的、格力、TCL 等万亿集群；山东青岛以海尔、海信领衔北方；安徽合肥与浙江慈溪分别称霸冰箱洗衣机产能与全球小家电出口。",
        "milestones": [
            {"year": "1984", "text": "张瑞敏在青岛砸毁 76 台不合格冰箱，树立中国家电品质丰碑"},
            {"year": "1991", "text": "格力电器在珠海组建，美的在顺德发力空调，珠三角家电起飞"},
            {"year": "2008", "text": "「家电下乡」工程全面推开，合肥承接产业转移成为白电大本营"},
            {"year": "2016", "text": "海尔并购 GE 家电、美的并购东芝白电与库卡，开启全球化品牌时代"},
            {"year": "2021", "text": "中国扫地机器人、洗地机、Mini LED 电视反向引领全球消费趋势"},
            {"year": "2024", "text": "「以旧换新」叠加 AI 智能家居浪潮，全行业营收逼近 2 万亿元"},
        ],
        "provinces": {
            "GD": 36.8, "SD": 16.5, "ZJ": 14.2, "AH": 12.8, "JS": 9.6, "SC": 3.4,
            "HB": 2.4, "SH": 1.6, "CQ": 1.1, "FJ": 0.9, "HA": 0.7,
        },
        "hubs": [
            "佛山顺德 · 中国家电之都 (粤)",
            "青岛 · 品牌白电与显示重镇 (鲁)",
            "合肥 · 全国最大冰洗生产基地 (皖)",
            "宁波慈溪 · 世界小家电之都 (浙)",
            "苏州 · 扫地机器人与吸尘器之都 (苏)",
            "珠海 / 中山 · 空调与厨卫集群 (粤)",
            "绵阳 · 西部彩电与智能家电基地 (川)",
            "芜湖 / 滁州 · 皖东智能家电带 (皖)",
        ],
        "giants": [
            "美的集团 Midea (粤)",
            "海尔智家 Haier (鲁)",
            "格力电器 Gree (粤)",
            "海信集团 Hisense (鲁)",
            "TCL 实业 (粤)",
            "科沃斯 / 追觅科技 (苏)",
            "石头科技 / 方太老板 (京/浙)",
            "长虹 / 创维 / 苏泊尔 (川/粤/浙)",
        ],
    },
    {
        "index": "43",
        "slug": "finance-capital",
        "name_zh": "金融中心与资本市场",
        "name_en": "Financial Centers & Capital Markets",
        "domain_zh": "金融物流与现代服务",
        "accent": "#4EE0B0",
        "is_gold": True,
        "image_motif": "services",
        "image_caption": "京沪粤港构成国家金融四大极核，统筹监管、要素市场与离岸枢纽",
        "pattern_key": "quad-hub",
        "pattern_label": "京沪粤港四大极核",
        "metric_label": "全国金融业增加值与资本市场综合实力省级占比 (2024)",
        "scale_kpi": {"label": "金融业增加值", "value": 9.85, "unit": "万亿元", "is_float": True, "decimals": 2, "sub": "银行业总资产超 440 万亿元"},
        "global_kpi": {"label": "全球金融中心", "value": 4, "unit": "席Top20", "is_float": False, "decimals": 0, "sub": "香港/上海/深圳/北京齐入前列"},
        "chain_summary": {
            "title": "国家金融四大极核 · 功能互补与多层次资本市场",
            "meta": "北京总部监管 × 上海要素市场 × 深圳创投科创 × 香港国际离岸",
            "row1_label": "核心金融极",
            "row1_items": ["广东(含深穗) 15.8%", "北京 14.2%", "上海 13.6%"],
            "row2_label": "离岸与区域枢纽",
            "row2_items": ["香港 全球最大离岸人民币中心", "浙江 数字金融与普惠高地", "川渝 西部金融中心"],
        },
        "narrative": "中国现代金融版图呈现清晰的「京沪粤港」四极分工：北京金融街汇聚央行与四大行总部；上海陆家嘴云集上交所、期货与黄金要素市场；广东深圳深交所与创投生态服务硬科技；香港则作为超级联系人联通全球资本。",
        "milestones": [
            {"year": "1990", "text": "上海证券交易所与深圳证券交易所相继开业，资本市场启航"},
            {"year": "1997", "text": "香港回归祖国，巩固全球离岸人民币与国际融资中心地位"},
            {"year": "2004", "text": "支付宝上线，中国移动支付与普惠金融科技开启全球领跑"},
            {"year": "2014", "text": "沪港通、深港通陆续开通，打通两地资本市场互联互通"},
            {"year": "2019", "text": "上海科创板开板并试点注册制，资本强力赋能硬核科技"},
            {"year": "2024", "text": "北交所扩容提质，「金融五篇大文章」引导耐心资本投向新质生产力"},
        ],
        "provinces": {
            "GD": 15.8, "BJ": 14.2, "SH": 13.6, "HK": 12.5, "JS": 9.4, "ZJ": 8.6,
            "SD": 5.2, "SC": 4.1, "FJ": 3.2, "HB": 2.6, "CQ": 2.4, "HA": 2.2,
            "TJ": 2.0, "HN": 1.6, "AH": 1.4, "SN": 1.2,
        },
        "hubs": [
            "北京金融街 · 国家金融管理中心 (京)",
            "上海陆家嘴 · 国际金融与要素市场中心 (沪)",
            "香港中环 · 国际离岸金融与资产中心 (港)",
            "深圳前海 / 福田 · 创投与财富管理中心 (粤)",
            "杭州钱江新城 · 数字金融与支付高地 (浙)",
            "广州珠江新城 · 绿色金融与期货枢纽 (粤)",
            "成都 / 重庆 · 西部双城金融中心 (川/渝)",
            "南京 / 苏州 · 长三角产业金融重镇 (苏)",
        ],
        "giants": [
            "工行 / 建行 / 农行 / 中行 (京)",
            "上交所 / 深交所 / 港交所 (沪/粤/港)",
            "中国平安 / 招商银行 (粤)",
            "中国人寿 / 中信集团 (京)",
            "交通银行 / 浦发 / 太平洋保险 (沪)",
            "蚂蚁集团 / 腾讯金融科技 (浙/粤)",
            "汇丰香港 / 中银香港 (港)",
            "深创投 / 中金公司 (粤/京)",
        ],
    },
]


def compute_bins(prov_shares):
    vals = sorted([v for v in prov_shares.values() if v > 0])
    if not vals:
        return [[0, 100]]
    mx = max(vals)
    # 5 clean monotonic percentage bins (stored in basis points x100 to mirror reference)
    cuts = [0.5, 2.0, 5.0, 12.0, max(15.0, round(mx + 0.5, 1))]
    if mx > 25:
        cuts = [1.0, 3.0, 8.0, 18.0, round(mx + 0.5, 1)]
    bins = []
    prev = 0.0
    for c in cuts:
        bins.append([int(round(prev * 100)), int(round(c * 100))])
        prev = c
    return bins


def build():
    fields = []
    leader_counts = {}

    for spec in MVP_SPECS:
        provs_raw = spec["provinces"]
        total = sum(provs_raw.values()) or 100.0
        # Normalize to exact 100.0%
        provs_norm = {k: round(v / total * 100.0, 2) for k, v in provs_raw.items()}

        # Adcode-keyed values (x100 integer score for smooth choropleth)
        provinces_by_adcode = {}
        region_sums = {r: 0.0 for r in ["华东", "华南", "华北", "华中", "西南", "西北", "东北"]}
        ranked = []

        for code, share in provs_norm.items():
            if code not in PROVINCE_META:
                continue
            adcode, name_zh, short_zh, region = PROVINCE_META[code]
            provinces_by_adcode[adcode] = int(round(share * 100))
            region_sums[region] = round(region_sums[region] + share, 2)
            ranked.append({
                "code": code,
                "adcode": adcode,
                "name_zh": name_zh,
                "short_zh": short_zh,
                "region": region,
                "share": round(share, 1),
            })

        ranked.sort(key=lambda x: x["share"], reverse=True)
        top5 = ranked[:5]
        top5_sum = sum(x["share"] for x in top5)
        others_share = max(0.0, round(100.0 - top5_sum, 1))
        top1 = ranked[0]
        top3_share = round(sum(x["share"] for x in ranked[:3]), 1)
        major_players = sum(1 for x in ranked if x["share"] >= 3.0)

        leader_counts[top1["code"]] = leader_counts.get(top1["code"], 0) + 1

        fields.append({
            "index": spec["index"],
            "slug": spec["slug"],
            "name_zh": spec["name_zh"],
            "name_en": spec["name_en"],
            "domain_zh": spec["domain_zh"],
            "accent": spec["accent"],
            "is_gold": spec["is_gold"],
            "image_motif": spec["image_motif"],
            "image_caption": spec["image_caption"],
            "pattern_key": spec["pattern_key"],
            "pattern_label": spec["pattern_label"],
            "metric_label": spec["metric_label"],
            "narrative": spec["narrative"],
            "milestones": spec["milestones"],
            "chain_summary": spec["chain_summary"],
            "hubs": spec["hubs"],
            "giants": spec["giants"],
            "provinces": provinces_by_adcode,
            "bins": compute_bins(provs_norm),
            "regions": region_sums,
            "top5": top5,
            "others": {"share": others_share},
            "kpis": {
                "top_prov_code": top1["code"],
                "top_prov_short": top1["short_zh"],
                "top_prov_zh": top1["name_zh"],
                "top_prov_share": top1["share"],
                "scale_kpi": spec["scale_kpi"],
                "global_kpi": spec["global_kpi"],
                "top3_share": top3_share,
                "major_players": major_players,
            },
        })

    leader_summary = []
    for code, cnt in sorted(leader_counts.items(), key=lambda kv: (-kv[1], kv[0])):
        _, name_zh, short_zh, _ = PROVINCE_META[code]
        leader_summary.append({"code": code, "name_zh": name_zh, "short_zh": short_zh, "count": cnt})

    # Major industrial cities coordinates for Intro Star Map
    intro_points = [
        {"name": "北京", "lon": 116.41, "lat": 39.90, "w": 95},
        {"name": "上海", "lon": 121.47, "lat": 31.23, "w": 100},
        {"name": "深圳", "lon": 114.06, "lat": 22.54, "w": 98},
        {"name": "广州", "lon": 113.26, "lat": 23.13, "w": 88},
        {"name": "苏州", "lon": 120.58, "lat": 31.30, "w": 92},
        {"name": "杭州", "lon": 120.15, "lat": 30.28, "w": 85},
        {"name": "南京", "lon": 118.80, "lat": 32.06, "w": 80},
        {"name": "合肥", "lon": 117.23, "lat": 31.82, "w": 82},
        {"name": "武汉", "lon": 114.30, "lat": 30.59, "w": 84},
        {"name": "成都", "lon": 104.07, "lat": 30.57, "w": 86},
        {"name": "重庆", "lon": 106.55, "lat": 29.56, "w": 83},
        {"name": "西安", "lon": 108.94, "lat": 34.34, "w": 78},
        {"name": "长沙", "lon": 112.94, "lat": 28.23, "w": 79},
        {"name": "青岛", "lon": 120.38, "lat": 36.07, "w": 76},
        {"name": "宁波", "lon": 121.55, "lat": 29.87, "w": 77},
        {"name": "佛山", "lon": 113.12, "lat": 23.02, "w": 78},
        {"name": "东莞", "lon": 113.75, "lat": 23.02, "w": 76},
        {"name": "常州", "lon": 119.97, "lat": 31.81, "w": 72},
        {"name": "无锡", "lon": 120.31, "lat": 31.49, "w": 75},
        {"name": "宁德", "lon": 119.55, "lat": 26.67, "w": 74},
        {"name": "新竹", "lon": 120.97, "lat": 24.80, "w": 92},
        {"name": "香港", "lon": 114.17, "lat": 22.32, "w": 90},
        {"name": "天津", "lon": 117.20, "lat": 39.08, "w": 74},
        {"name": "郑州", "lon": 113.62, "lat": 34.75, "w": 75},
        {"name": "济南", "lon": 117.12, "lat": 36.65, "w": 72},
        {"name": "沈阳", "lon": 123.43, "lat": 41.80, "w": 68},
        {"name": "大连", "lon": 121.61, "lat": 38.91, "w": 68},
        {"name": "长春", "lon": 125.32, "lat": 43.82, "w": 66},
        {"name": "哈尔滨", "lon": 126.53, "lat": 45.80, "w": 65},
        {"name": "鄂尔多斯", "lon": 109.78, "lat": 39.61, "w": 70},
        {"name": "榆林", "lon": 109.73, "lat": 38.29, "w": 68},
        {"name": "大同", "lon": 113.30, "lat": 40.08, "w": 60},
        {"name": "徐州", "lon": 117.28, "lat": 34.21, "w": 68},
        {"name": "宜宾", "lon": 104.64, "lat": 28.75, "w": 66},
        {"name": "宜春", "lon": 114.42, "lat": 27.81, "w": 55},
        {"name": "柳州", "lon": 109.43, "lat": 24.33, "w": 58},
        {"name": "昆明", "lon": 102.83, "lat": 24.88, "w": 62},
        {"name": "贵阳", "lon": 106.63, "lat": 26.65, "w": 58},
        {"name": "乌鲁木齐", "lon": 87.62, "lat": 43.83, "w": 62},
        {"name": "厦门", "lon": 118.09, "lat": 24.48, "w": 68},
        {"name": "泉州", "lon": 118.68, "lat": 24.87, "w": 70},
        {"name": "福州", "lon": 119.30, "lat": 26.07, "w": 66},
        {"name": "南昌", "lon": 115.86, "lat": 28.68, "w": 60},
        {"name": "包头", "lon": 109.84, "lat": 40.66, "w": 62},
        {"name": "太原", "lon": 112.55, "lat": 37.87, "w": 60},
        {"name": "石家庄", "lon": 114.51, "lat": 38.04, "w": 62},
        {"name": "唐山", "lon": 118.18, "lat": 39.63, "w": 66},
        {"name": "烟台", "lon": 121.45, "lat": 37.46, "w": 66},
        {"name": "三亚", "lon": 109.51, "lat": 18.25, "w": 52},
        {"name": "拉萨", "lon": 91.17, "lat": 29.65, "w": 42},
        {"name": "西宁", "lon": 101.78, "lat": 36.62, "w": 48},
        {"name": "兰州", "lon": 103.83, "lat": 36.06, "w": 54},
    ]

    payload = {
        "meta": {
            "title": "中国各产业版图分布图谱",
            "subtitle": "8 大产业板块 × 48 个核心门类 · 34 省级行政区全景实力分布",
            "window": "2024–2025",
            "total_catalog": len(ALL_48_CATALOG),
            "live_count": len(fields),
            "sectors": [{"name": s[0], "color": s[1]} for s in SECTORS],
            "leader_summary": leader_summary,
        },
        "catalog": ALL_48_CATALOG,
        "intro_points": intro_points,
        "fields": fields,
    }

    out_path = os.path.join(DATA_DIR, "mvp_data.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"Generated MVP dataset: {len(fields)} flagship slides + {len(ALL_48_CATALOG)} catalog items -> {out_path}")


if __name__ == "__main__":
    build()
