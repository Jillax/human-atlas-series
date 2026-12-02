#!/usr/bin/env python3
"""
Master Catalog for 《中国各产业版图分布图谱》:
8 Sectors x 60 Core Industries (Single Source of Truth, zero forced mashups).
"""

SECTORS_60 = [
    ("农林牧渔与大国粮仓", "#76CC5C"),
    ("能源底座与战略矿产", "#F0B94B"),
    ("基础工业与新材料", "#F483AD"),
    ("装备制造与大国重器", "#FF8A65"),
    ("立体交通与空天海洋", "#45D0E6"),
    ("电子信息与数字智能", "#5B9CF6"),
    ("轻工消费与医药健康", "#A67CE0"),
    ("金融物流与现代服务", "#4EE0B0"),
]

SECTOR_COLOR = dict(SECTORS_60)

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

INDUSTRIES_60 = [
    # Ⅰ. 农林牧渔与大国粮仓 (01-07)
    {"index": "01", "slug": "grain-seeds", "name_zh": "粮食主产与现代种业", "name_en": "Grain Production & Modern Seed Industry", "domain_zh": "农林牧渔与大国粮仓", "is_gold": True, "motif": "agri"},
    {"index": "02", "slug": "vegetables-fruits", "name_zh": "蔬菜瓜果与设施农业", "name_en": "Vegetables, Fruits & Protected Agriculture", "domain_zh": "农林牧渔与大国粮仓", "is_gold": False, "motif": "agri"},
    {"index": "03", "slug": "livestock-dairy", "name_zh": "畜牧养殖与肉蛋奶", "name_en": "Livestock Farming, Meat, Eggs & Dairy", "domain_zh": "农林牧渔与大国粮仓", "is_gold": False, "motif": "agri"},
    {"index": "04", "slug": "marine-fishery", "name_zh": "海洋渔业与水产养殖", "name_en": "Marine Fishery & Aquaculture", "domain_zh": "农林牧渔与大国粮仓", "is_gold": False, "motif": "agri"},
    {"index": "05", "slug": "tea-specialty", "name_zh": "茶叶与特色经济作物", "name_en": "Tea & Specialty Cash Crops", "domain_zh": "农林牧渔与大国粮仓", "is_gold": False, "motif": "agri"},
    {"index": "06", "slug": "cotton-sugar-oil", "name_zh": "棉花糖料与油料作物", "name_en": "Cotton, Sugar & Oilseed Crops", "domain_zh": "农林牧渔与大国粮仓", "is_gold": False, "motif": "agri"},
    {"index": "07", "slug": "forestry-bamboo", "name_zh": "现代林业与竹木加工", "name_en": "Modern Forestry & Bamboo-Timber Processing", "domain_zh": "农林牧渔与大国粮仓", "is_gold": False, "motif": "agri"},

    # Ⅱ. 能源底座与战略矿产 (08-14)
    {"index": "08", "slug": "coal-energy", "name_zh": "煤炭开采与现代煤化工", "name_en": "Coal Mining & Modern Coal-to-Chemicals", "domain_zh": "能源底座与战略矿产", "is_gold": True, "motif": "energy"},
    {"index": "09", "slug": "oil-gas", "name_zh": "油气开采与油气炼化", "name_en": "Oil & Natural Gas Extraction & Refining", "domain_zh": "能源底座与战略矿产", "is_gold": False, "motif": "energy"},
    {"index": "10", "slug": "rare-earth-minerals", "name_zh": "稀土锂钨与战略矿产", "name_en": "Rare Earths, Lithium, Tungsten & Critical Minerals", "domain_zh": "能源底座与战略矿产", "is_gold": True, "motif": "energy"},
    {"index": "11", "slug": "hydropower", "name_zh": "水力发电与西电东送", "name_en": "Hydropower & West-to-East Power Transmission", "domain_zh": "能源底座与战略矿产", "is_gold": False, "motif": "energy"},
    {"index": "12", "slug": "solar-pv", "name_zh": "光伏制造与硅料全链", "name_en": "Solar PV Manufacturing & Polysilicon Chain", "domain_zh": "能源底座与战略矿产", "is_gold": True, "motif": "energy"},
    {"index": "13", "slug": "wind-power", "name_zh": "风电装备与海上风电", "name_en": "Wind Power Equipment & Offshore Wind", "domain_zh": "能源底座与战略矿产", "is_gold": False, "motif": "energy"},
    {"index": "14", "slug": "nuclear-uhv", "name_zh": "核电运营与特高压电网", "name_en": "Nuclear Power & Ultra-High Voltage Grid", "domain_zh": "能源底座与战略矿产", "is_gold": False, "motif": "energy"},

    # Ⅲ. 基础工业与新材料 (15-22) — 拆出橡胶轮胎 & 现代造纸包装
    {"index": "15", "slug": "steel-special", "name_zh": "钢铁冶炼与特种钢材", "name_en": "Iron, Steel Smelting & Specialty Alloys", "domain_zh": "基础工业与新材料", "is_gold": False, "motif": "materials"},
    {"index": "16", "slug": "petrochem-fine", "name_zh": "石油化工与精细化工", "name_en": "Petrochemicals & Fine Chemicals", "domain_zh": "基础工业与新材料", "is_gold": False, "motif": "materials"},
    {"index": "17", "slug": "cement-glass", "name_zh": "水泥玻璃与绿色建材", "name_en": "Cement, Float Glass & Green Building Materials", "domain_zh": "基础工业与新材料", "is_gold": False, "motif": "materials"},
    {"index": "18", "slug": "aluminum-copper", "name_zh": "铜铝冶炼与轻量化合金", "name_en": "Copper, Aluminum Smelting & Light Alloys", "domain_zh": "基础工业与新材料", "is_gold": False, "motif": "materials"},
    {"index": "19", "slug": "lithium-battery", "name_zh": "动力与储能锂电池", "name_en": "Power & Energy Storage Lithium Batteries", "domain_zh": "基础工业与新材料", "is_gold": True, "motif": "materials"},
    {"index": "20", "slug": "advanced-materials", "name_zh": "化工新材料与碳纤维", "name_en": "Advanced Chemical Materials & Carbon Fiber", "domain_zh": "基础工业与新材料", "is_gold": False, "motif": "materials"},
    {"index": "21", "slug": "rubber-tires", "name_zh": "橡胶轮胎与橡塑制品", "name_en": "Rubber Tires & Polymer Manufacturing", "domain_zh": "基础工业与新材料", "is_gold": False, "motif": "materials"},
    {"index": "22", "slug": "paper-packaging", "name_zh": "现代造纸与绿色包装", "name_en": "Modern Papermaking & Green Packaging", "domain_zh": "基础工业与新材料", "is_gold": False, "motif": "materials"},

    # Ⅳ. 装备制造与大国重器 (23-30) — 拆出农业机械 & 通用机械泵阀电梯
    {"index": "23", "slug": "cnc-machine-tools", "name_zh": "工业母机与数控机床", "name_en": "Industrial Mother Machines & CNC Tools", "domain_zh": "装备制造与大国重器", "is_gold": False, "motif": "machinery"},
    {"index": "24", "slug": "construction-machinery", "name_zh": "工程机械与矿山装备", "name_en": "Construction & Heavy Mining Machinery", "domain_zh": "装备制造与大国重器", "is_gold": True, "motif": "machinery"},
    {"index": "25", "slug": "industrial-robotics", "name_zh": "工业机器人与智能产线", "name_en": "Industrial Robotics & Smart Production Lines", "domain_zh": "装备制造与大国重器", "is_gold": False, "motif": "machinery"},
    {"index": "26", "slug": "power-turbines", "name_zh": "发电装备与重型燃机", "name_en": "Power Generation Equipment & Heavy Turbines", "domain_zh": "装备制造与大国重器", "is_gold": False, "motif": "machinery"},
    {"index": "27", "slug": "laser-additive", "name_zh": "激光加工与增材制造", "name_en": "Laser Processing & Additive Manufacturing", "domain_zh": "装备制造与大国重器", "is_gold": False, "motif": "machinery"},
    {"index": "28", "slug": "instruments-sensors", "name_zh": "仪器仪表与工业传感器", "name_en": "Precision Instruments & Industrial Sensors", "domain_zh": "装备制造与大国重器", "is_gold": False, "motif": "machinery"},
    {"index": "29", "slug": "agri-machinery", "name_zh": "农业机械与智慧农机", "name_en": "Agricultural & Smart Farming Machinery", "domain_zh": "装备制造与大国重器", "is_gold": False, "motif": "machinery"},
    {"index": "30", "slug": "general-machinery", "name_zh": "通用机械与泵阀电梯", "name_en": "General Machinery, Pumps, Valves & Elevators", "domain_zh": "装备制造与大国重器", "is_gold": False, "motif": "machinery"},

    # Ⅴ. 立体交通与空天海洋 (31-37)
    {"index": "31", "slug": "nev-auto", "name_zh": "汽车制造与新能源汽车", "name_en": "Automotive & New Energy Vehicle Manufacturing", "domain_zh": "立体交通与空天海洋", "is_gold": True, "motif": "mobility"},
    {"index": "32", "slug": "auto-parts-adas", "name_zh": "汽车零部件与智能驾驶", "name_en": "Automotive Components & Intelligent Driving", "domain_zh": "立体交通与空天海洋", "is_gold": False, "motif": "mobility"},
    {"index": "33", "slug": "high-speed-rail", "name_zh": "轨道交通与高铁装备", "name_en": "Rail Transit & High-Speed Train Equipment", "domain_zh": "立体交通与空天海洋", "is_gold": False, "motif": "mobility"},
    {"index": "34", "slug": "shipbuilding-marine", "name_zh": "船舶制造与海洋工程", "name_en": "Shipbuilding & Offshore Marine Engineering", "domain_zh": "立体交通与空天海洋", "is_gold": True, "motif": "mobility"},
    {"index": "35", "slug": "aviation-c919", "name_zh": "航空制造与民用大飞机", "name_en": "Aviation Manufacturing & Commercial Aircraft", "domain_zh": "立体交通与空天海洋", "is_gold": False, "motif": "mobility"},
    {"index": "36", "slug": "commercial-space", "name_zh": "商业航天与卫星应用", "name_en": "Commercial Spaceflight & Satellite Applications", "domain_zh": "立体交通与空天海洋", "is_gold": False, "motif": "mobility"},
    {"index": "37", "slug": "uav-low-altitude", "name_zh": "无人机与低空经济", "name_en": "Unmanned Aerial Vehicles & Low-Altitude Economy", "domain_zh": "立体交通与空天海洋", "is_gold": False, "motif": "mobility"},

    # Ⅵ. 电子信息与数字智能 (38-44)
    {"index": "38", "slug": "semiconductors", "name_zh": "集成电路与半导体全链", "name_en": "Integrated Circuits & Semiconductor Value Chain", "domain_zh": "电子信息与数字智能", "is_gold": True, "motif": "digital"},
    {"index": "39", "slug": "display-opto", "name_zh": "新型显示与光学光电", "name_en": "Next-Gen Displays & Optoelectronics", "domain_zh": "电子信息与数字智能", "is_gold": False, "motif": "digital"},
    {"index": "40", "slug": "consumer-electronics", "name_zh": "消费电子与智能终端", "name_en": "Consumer Electronics & Smart Devices", "domain_zh": "电子信息与数字智能", "is_gold": False, "motif": "digital"},
    {"index": "41", "slug": "telecom-5g", "name_zh": "通信设备与5G光通信", "name_en": "Telecom Equipment & 5G Optical Networks", "domain_zh": "电子信息与数字智能", "is_gold": False, "motif": "digital"},
    {"index": "42", "slug": "compute-east-west", "name_zh": "算力中心与东数西算", "name_en": "Computing Centers & East-Data-West-Compute", "domain_zh": "电子信息与数字智能", "is_gold": False, "motif": "digital"},
    {"index": "43", "slug": "ai-software", "name_zh": "人工智能与基础软件", "name_en": "Artificial Intelligence & Foundation Software", "domain_zh": "电子信息与数字智能", "is_gold": True, "motif": "digital"},
    {"index": "44", "slug": "ecommerce-platforms", "name_zh": "互联网平台与跨境电商", "name_en": "Internet Platforms & Cross-Border E-Commerce", "domain_zh": "电子信息与数字智能", "is_gold": False, "motif": "digital"},

    # Ⅶ. 轻工消费与医药健康 (45-53) — 拆出定制家居、日用小商品、中医药、高端医疗器械
    {"index": "45", "slug": "textile-apparel", "name_zh": "纺织化纤与鞋服箱包", "name_en": "Textiles, Apparel, Footwear & Bags", "domain_zh": "轻工消费与医药健康", "is_gold": False, "motif": "consumer"},
    {"index": "46", "slug": "smart-appliances", "name_zh": "智能家电与厨卫生态", "name_en": "Smart Home Appliances & Kitchen Ecosystem", "domain_zh": "轻工消费与医药健康", "is_gold": True, "motif": "consumer"},
    {"index": "47", "slug": "furniture-home", "name_zh": "定制家居与家具制造", "name_en": "Custom Home Furnishing & Furniture Manufacturing", "domain_zh": "轻工消费与医药健康", "is_gold": False, "motif": "consumer"},
    {"index": "48", "slug": "smallgoods-toys", "name_zh": "日用轻工与小商品集群", "name_en": "Daily Light Goods, Toys & Small Commodities", "domain_zh": "轻工消费与医药健康", "is_gold": False, "motif": "consumer"},
    {"index": "49", "slug": "food-beverages", "name_zh": "食品饮料与休闲预制菜", "name_en": "Food, Beverages & Ready-to-Eat Processing", "domain_zh": "轻工消费与医药健康", "is_gold": False, "motif": "consumer"},
    {"index": "50", "slug": "baijiu-brewing", "name_zh": "名优白酒与酿酒产业", "name_en": "Chinese Baijiu & Alcoholic Brewing Industry", "domain_zh": "轻工消费与医药健康", "is_gold": True, "motif": "consumer"},
    {"index": "51", "slug": "biopharma", "name_zh": "生物医药与创新药研发", "name_en": "Biopharmaceuticals & Innovative Drug R&D", "domain_zh": "轻工消费与医药健康", "is_gold": False, "motif": "consumer"},
    {"index": "52", "slug": "tcm-herbs", "name_zh": "中医药与道地药材", "name_en": "Traditional Chinese Medicine & Medicinal Herbs", "domain_zh": "轻工消费与医药健康", "is_gold": False, "motif": "consumer"},
    {"index": "53", "slug": "medical-devices", "name_zh": "高端医疗器械与影像", "name_en": "High-End Medical Devices & Diagnostic Imaging", "domain_zh": "轻工消费与医药健康", "is_gold": False, "motif": "consumer"},

    # Ⅷ. 金融物流与现代服务 (54-60)
    {"index": "54", "slug": "finance-capital", "name_zh": "金融中心与资本市场", "name_en": "Financial Centers & Capital Markets", "domain_zh": "金融物流与现代服务", "is_gold": True, "motif": "services"},
    {"index": "55", "slug": "ports-shipping", "name_zh": "港口航运与集装箱贸易", "name_en": "Mega Ports, Shipping & Container Trade", "domain_zh": "金融物流与现代服务", "is_gold": False, "motif": "services"},
    {"index": "56", "slug": "express-logistics", "name_zh": "快递物流与航空货运", "name_en": "Express Delivery & Air Cargo Logistics", "domain_zh": "金融物流与现代服务", "is_gold": False, "motif": "services"},
    {"index": "57", "slug": "mega-infrastructure", "name_zh": "建筑工程与超级基建", "name_en": "Construction Engineering & Mega Infrastructure", "domain_zh": "金融物流与现代服务", "is_gold": False, "motif": "services"},
    {"index": "58", "slug": "expo-dutyfree", "name_zh": "商贸会展与免税零售", "name_en": "Trade Exhibitions & Duty-Free Retail", "domain_zh": "金融物流与现代服务", "is_gold": False, "motif": "services"},
    {"index": "59", "slug": "culture-tourism", "name_zh": "文化旅游与演艺文旅", "name_en": "Cultural Tourism & Performing Arts", "domain_zh": "金融物流与现代服务", "is_gold": False, "motif": "services"},
    {"index": "60", "slug": "film-gaming", "name_zh": "影视动漫与数字游戏", "name_en": "Film, Animation & Digital Gaming", "domain_zh": "金融物流与现代服务", "is_gold": False, "motif": "services"},
]

for item in INDUSTRIES_60:
    item["accent"] = SECTOR_COLOR[item["domain_zh"]]
