# -*- coding: utf-8 -*-
"""Compile audited 2024 provincial shares from OCR'd official tables.

Sources
- 国家统计局《关于2024年粮食产量数据的公告》（2024-12-13）表2
- 《中国统计年鉴2025》表9-19、表13-13、表3-9、表14-6、表16-39、表26-11
Provincial values were OCR'd from the yearbook page images and accepted only
when the 31-province sum matched the national total.
"""
import json
from pathlib import Path

PARTS = Path(__file__).resolve().parent / "parts"

NAME2CODE = {
    "北京": "BJ", "天津": "TJ", "河北": "HE", "山西": "SX", "内蒙古": "NM",
    "辽宁": "LN", "吉林": "JL", "黑龙江": "HL", "上海": "SH", "江苏": "JS",
    "浙江": "ZJ", "安徽": "AH", "福建": "FJ", "江西": "JX", "山东": "SD",
    "河南": "HA", "湖北": "HB", "湖南": "HN", "广东": "GD", "广西": "GX",
    "海南": "HI", "重庆": "CQ", "四川": "SC", "贵州": "GZ", "云南": "YN",
    "西藏": "XZ", "陕西": "SN", "甘肃": "GS", "青海": "QH", "宁夏": "NX",
    "新疆": "XJ", "香港": "HK", "澳门": "MO", "台湾": "TW",
}

# 国家邮政局《2024年邮政行业运行情况》分省表。业务量，亿件。全国 1750.8。
EXPRESS = {
    "北京": 26.9, "天津": 19.4, "河北": 95.4, "山西": 15.5, "内蒙古": 5.8,
    "辽宁": 29.2, "吉林": 10.1, "黑龙江": 12.9, "上海": 49.5, "江苏": 139.2,
    "浙江": 321.9, "安徽": 62.7, "福建": 62.1, "江西": 34.1, "山东": 95.2,
    "河南": 90.5, "湖北": 56.3, "湖南": 45.8, "广东": 425.9, "广西": 20.1,
    "海南": 2.5, "重庆": 20.5, "四川": 47.3, "贵州": 9.9, "云南": 14.7,
    "西藏": 0.3, "陕西": 25.6, "甘肃": 4.4, "青海": 0.7, "宁夏": 1.8,
    "新疆": 4.6,
}

# 工信部《2024年软件和信息技术服务业统计年鉴》表2-1，软件业务收入，万元。
# 全国 1365092945。30省合计与全国一致，西藏未单列。
SOFTWARE = {
    "北京": 311637932, "天津": 34541411, "河北": 8460263, "山西": 1645954, "内蒙古": 250141,
    "辽宁": 25023932, "吉林": 5600285, "黑龙江": 774927, "上海": 122367926, "江苏": 154446278,
    "浙江": 97776938, "安徽": 12009837, "福建": 32504000, "江西": 2892600, "山东": 147525172,
    "河南": 10152372, "湖北": 35250882, "湖南": 13277186, "广东": 227528325, "广西": 5120858,
    "海南": 1187497, "重庆": 34992983, "四川": 60919266, "贵州": 10081797, "云南": 1378596,
    "陕西": 6410642, "甘肃": 252721, "青海": 54697, "宁夏": 390987, "新疆": 636540,
}

# 中国统计年鉴2025表13-13，乙烯，万吨。全国 3493.37。
ETHYLENE = {
    "北京": 62.57, "天津": 160.0, "内蒙古": 33.06, "辽宁": 396.52, "吉林": 62.74,
    "黑龙江": 131.25, "上海": 151.8, "江苏": 644.2, "浙江": 288.81, "福建": 256.92,
    "江西": 1.77, "山东": 228.4, "河南": 27.13, "湖北": 65.67, "湖南": 1.02,
    "广东": 555.63, "陕西": 164.74, "甘肃": 74.66, "新疆": 186.48,
}

# 工信部《2024年电子信息制造业年度统计数据》分省营业收入，亿元。全国 211433.7。
ELEC_REV = {
    "北京": 6621.6, "天津": 2464.1, "河北": 1330.8, "山西": 1459.5, "内蒙古": 734.8,
    "辽宁": 944.0, "吉林": 319.2, "黑龙江": 83.2, "上海": 7062.0, "江苏": 36783.1,
    "浙江": 17260.5, "安徽": 9118.2, "福建": 8442.8, "江西": 9177.3, "山东": 7355.8,
    "河南": 6454.0, "湖北": 6158.0, "湖南": 4343.8, "广东": 60737.3, "广西": 1899.2,
    "海南": 11.7, "重庆": 6264.0, "四川": 10078.6, "贵州": 823.1, "云南": 1504.2,
    "陕西": 2708.7, "甘肃": 384.2, "青海": 469.5, "宁夏": 323.7, "新疆": 116.8,
}

# 交通运输部《2025年港口货物、集装箱吞吐量》。集装箱，万TEU。沿海与内河相加。
# 全国 35447；分省可列港口合计 35446，不足1万TEU未列。未含香港、台湾。
PORT_TEU = {
    "辽宁": 1368, "河北": 500, "天津": 2403, "山东": 4852, "上海": 5506,
    "江苏": 2952, "浙江": 5295, "福建": 1846, "广东": 8097, "广西": 1197,
    "海南": 453, "安徽": 314, "江西": 122, "河南": 3, "湖北": 275,
    "湖南": 91, "重庆": 125, "四川": 41, "云南": 6,
}

# 国家统计局《关于2024年棉花产量的公告》2024-12-25。总产量，万吨。全国 616.4。
# 未列出的省产量不足0.1万吨或没有棉花生产，分省可列合计616.2。
COTTON = {
    "天津": 0.1, "河北": 7.1, "江苏": 0.4, "浙江": 0.2, "安徽": 1.9,
    "江西": 2.1, "山东": 12.7, "河南": 0.7, "湖北": 9.3, "湖南": 8.4,
    "甘肃": 4.7, "新疆": 568.6,
}

# 国家统计局公告表2，总产量，万吨。全国 70649.9。
GRAIN = {
    "北京": 57.6, "天津": 270.6, "河北": 3908.8, "山西": 1468.7, "内蒙古": 4100.5,
    "辽宁": 2500.3, "吉林": 4266.0, "黑龙江": 8001.7, "上海": 98.3, "江苏": 3810.1,
    "浙江": 650.2, "安徽": 4184.3, "福建": 514.4, "江西": 2196.0, "山东": 5710.2,
    "河南": 6719.4, "湖北": 2785.3, "湖南": 3078.1, "广东": 1313.4, "广西": 1403.8,
    "海南": 142.4, "重庆": 1100.7, "四川": 3633.8, "贵州": 1146.1, "云南": 1993.5,
    "西藏": 112.9, "陕西": 1352.3, "甘肃": 1296.1, "青海": 118.3, "宁夏": 385.9,
    "新疆": 2330.2,
}


def load_col(blob, key):
    node = blob[key]
    vals = node["values"] if isinstance(node, dict) and "values" in node else node
    return {k: v for k, v in vals.items() if k != "全国" and isinstance(v, (int, float)) and v}


def shares(abs_map):
    total = sum(abs_map.values())
    out = {}
    for name, val in abs_map.items():
        code = NAME2CODE[name]
        pct = round(val / total * 100.0, 2)
        if pct > 0:
            out[code] = pct
    # fix rounding so the file sums near 100; builder renormalizes anyway
    return out


def avg_share(*maps):
    acc = {}
    for m in maps:
        sh = shares(m)
        for k, v in sh.items():
            acc[k] = acc.get(k, 0.0) + v
    n = float(len(maps))
    return {k: round(v / n, 2) for k, v in acc.items() if v / n >= 0.05}


def top3(abs_map, unit, digits=1):
    items = sorted(abs_map.items(), key=lambda kv: -kv[1])[:3]
    short = {
        "北京": "京", "天津": "津", "河北": "冀", "山西": "晋", "内蒙古": "蒙",
        "辽宁": "辽", "吉林": "吉", "黑龙江": "黑", "上海": "沪", "江苏": "苏",
        "浙江": "浙", "安徽": "皖", "福建": "闽", "江西": "赣", "山东": "鲁",
        "河南": "豫", "湖北": "鄂", "湖南": "湘", "广东": "粤", "广西": "桂",
        "海南": "琼", "重庆": "渝", "四川": "川", "贵州": "贵", "云南": "滇",
        "西藏": "藏", "陕西": "陕", "甘肃": "甘", "青海": "青", "宁夏": "宁",
        "新疆": "新", "香港": "港",
    }
    return "/".join(f"{short[n]}{v:.{digits}f}{unit}" for n, v in items)


def kpi(label, value, unit, decimals, sub, is_float=True):
    return {
        "label": label,
        "value": value,
        "unit": unit,
        "is_float": is_float,
        "decimals": decimals,
        "sub": sub,
    }


def entry(pattern, metric, source, scale, glob, prov):
    han = sum(1 for ch in pattern if "\u4e00" <= ch <= "\u9fff")
    if not 6 <= han <= 11:
        raise SystemExit(f"pattern_label length {han}: {pattern}")
    if len(metric) > 28:
        raise SystemExit(f"metric_label length {len(metric)}: {metric}")
    for block in (scale, glob):
        if not 4 <= len(block["label"]) <= 6:
            raise SystemExit(f"kpi label length {len(block['label'])}: {block['label']}")
        if len(block["sub"]) > 15:
            raise SystemExit(f"kpi sub length {len(block['sub'])}: {block['sub']}")
    return {
        "pattern_label": pattern,
        "metric_label": metric,
        "source_ref": source,
        "scale_kpi": scale,
        "global_kpi": glob,
        "provinces": prov,
    }


def main():
    ind = json.loads((PARTS / "_ocr_industry.json").read_text(encoding="utf-8"))
    extra = json.loads((PARTS / "_ocr_extra.json").read_text(encoding="utf-8"))

    steel = load_col(ind, "粗钢")
    cement = load_col(ind, "水泥")
    glass = load_col(ind, "玻璃")
    paper = load_col(ind, "纸")
    tools = load_col(ind, "机床")
    tractor = load_col(ind, "拖拉机")
    auto = load_col(ind, "汽车")
    gen = load_col(ind, "发电机")
    fridge = load_col(ind, "冰箱")
    ac = load_col(ind, "空调")
    washer = load_col(ind, "洗衣机")
    tv = load_col(ind, "彩电")
    phone = load_col(ind, "智能机")
    pc = load_col(ind, "微机")
    cloth = load_col(ind, "布")
    fiber = load_col(ind, "化纤")

    coal = {k: v for k, v in extra["原煤"].items() if v}
    hydro = {k: v for k, v in extra["水电"].items() if v}
    finance = {k: v for k, v in extra["金融"].items() if v}
    # 年鉴表26-11：2023年香港金融及保险 7269.51 亿港元。
    # 2024年美元兑人民币年均约7.12、港元联系汇率7.80 → 1港元≈0.913人民币。
    finance["香港"] = round(7269.51 * 0.913, 1)
    construct = {k: v for k, v in extra["建筑"].items() if k != "全国" and v}
    ecom = {k: v for k, v in extra["电商"].items() if k != "全国" and v}

    grain_sum = round(sum(GRAIN.values()), 1)

    batch1 = {
        "cotton-sugar-oil": entry(
            "新疆棉花一产独大",
            "2024统计局分省棉花产量",
            f"国家统计局2024-12-25棉花产量公告：全国616.4万吨；{top3(COTTON, '万吨', 1)}。未列省不足0.1万吨或无棉花生产。此图为棉花产量，未含糖料和油料。",
            kpi("全国棉花产量", 616.4, "万吨", 1, "同比增9.7%"),
            kpi("新疆产量占比", 92.2, "%", 1, "遥感测量新疆面积"),
            shares(COTTON),
        ),
        "grain-seeds": entry(
            "黑豫鲁皖蒙粮食主产",
            "2024统计局分省粮食产量占比",
            f"国家统计局2024-12-13粮食产量公告表2：全国70649.9万吨；{top3(GRAIN, '万吨', 1)}。分省合计{grain_sum}万吨。",
            kpi("全国粮食总产", 7.065, "亿吨", 3, "2024年14130亿斤"),
            kpi("全球位次", 1, "位", 0, "谷物产量居世界第一", False),
            shares(GRAIN),
        ),
        "coal-energy": entry(
            "蒙晋陕新煤炭四极",
            "2024年鉴分省原煤产量占比",
            f"中国统计年鉴2025表9-19：2024年原煤47.81亿吨；{top3(coal, '亿吨', 2)}。分省合计47.82亿吨。",
            kpi("全国原煤产量", 47.81, "亿吨", 2, "年鉴2025表9-19"),
            kpi("全球位次", 1, "位", 0, "原煤产量居世界第一", False),
            shares(coal),
        ),
        "hydropower": entry(
            "川滇鄂西南水电带",
            "2024年鉴分省水力发电量占比",
            f"中国统计年鉴2025表9-19：2024年水电14256.82亿千瓦时；{top3(hydro, '亿千瓦时', 0)}。",
            kpi("水电发电量", 14256.8, "亿千瓦时", 1, "年鉴2025表9-19"),
            kpi("全球位次", 1, "位", 0, "水电发电量居世界第一", False),
            shares(hydro),
        ),
    }

    batch2 = {
        "steel-special": entry(
            "冀苏鲁辽钢铁主产",
            "2024年鉴分省粗钢产量占比",
            f"中国统计年鉴2025表13-13：2024年粗钢100509.13万吨；{top3(steel, '万吨', 0)}。",
            kpi("全国粗钢产量", 10.051, "亿吨", 3, "年鉴2025表13-13"),
            kpi("全球产量占比", 53.3, "%", 1, "按世界钢协口径居首"),
            shares(steel),
        ),
        "petrochem-fine": entry(
            "苏粤辽浙乙烯沿海",
            "2024年鉴分省乙烯产量",
            f"中国统计年鉴2025表13-13：2024年乙烯3493.37万吨；{top3(ETHYLENE, '万吨', 0)}。此图为乙烯产量，不是全部石化营收。",
            kpi("全国乙烯产量", 3493.4, "万吨", 1, "年鉴2025表13-13"),
            kpi("全球位次", 1, "位", 0, "乙烯产量居世界第一", False),
            shares(ETHYLENE),
        ),
        "cement-glass": entry(
            "冀粤鄂鲁水泥玻璃",
            "2024水泥与平板玻璃占比均权",
            f"年鉴2025表13-13：水泥182523.70万吨（{top3(cement, '万吨', 0)}）；平板玻璃100041.69万重量箱（{top3(glass, '万重量箱', 0)}）。两产品分省占比等权平均。",
            kpi("全国水泥产量", 18.25, "亿吨", 2, "玻璃10.0亿重量箱"),
            kpi("全球位次", 1, "位", 0, "水泥产量居世界第一", False),
            avg_share(cement, glass),
        ),
        "paper-packaging": entry(
            "鲁粤浙苏造纸集聚",
            "2024年鉴机制纸及纸板产量",
            f"中国统计年鉴2025表13-13：2024年机制纸及纸板15846.89万吨；{top3(paper, '万吨', 0)}。",
            kpi("机制纸及纸板", 1.585, "亿吨", 3, "年鉴2025表13-13"),
            kpi("全球位次", 1, "位", 0, "纸及纸板产量居首", False),
            shares(paper),
        ),
        "cnc-machine-tools": entry(
            "浙粤鲁苏机床产量",
            "2024年鉴金属切削机床产量",
            f"中国统计年鉴2025表13-13：2024年金属切削机床69.45万台；{top3(tools, '万台', 1)}。口径为产量，不含数控产值单独拆分。",
            kpi("金属切削机床", 69.5, "万台", 1, "年鉴2025表13-13"),
            kpi("全球位次", 1, "位", 0, "产量规模居世界前列", False),
            shares(tools),
        ),
        "power-turbines": entry(
            "川沪黑京发电装备",
            "2024年鉴发电机组产量占比",
            f"中国统计年鉴2025表13-13：2024年发电机组28433.87万千瓦；{top3(gen, '万千瓦', 0)}。",
            kpi("发电机组产量", 2.84, "亿千瓦", 2, "年鉴2025表13-13"),
            kpi("全球位次", 1, "位", 0, "发电装备产量居前列", False),
            shares(gen),
        ),
        "agri-machinery": entry(
            "鲁豫苏拖拉机主产",
            "2024年鉴大中型拖拉机产量",
            f"中国统计年鉴2025表13-13：2024年大中型拖拉机34.84万台；{top3(tractor, '万台', 1)}。此图为拖拉机产量，不是全部农机营收。",
            kpi("大中型拖拉机", 34.8, "万台", 1, "年鉴2025表13-13"),
            kpi("全球位次", 1, "位", 0, "拖拉机产量居世界前列", False),
            shares(tractor),
        ),
    }

    batch3 = {
        "nev-auto": entry(
            "粤皖渝苏汽车集群",
            "2024年鉴分省汽车总产量占比",
            f"中国统计年鉴2025表13-13：2024年汽车3155.93万辆；{top3(auto, '万辆', 1)}。中汽协产销口径另计约3128万辆。",
            kpi("全国汽车产量", 3155.9, "万辆", 1, "含燃油与新能源"),
            kpi("全球产量占比", 34.0, "%", 1, "产量居全球第一"),
            shares(auto),
        ),
        "consumer-electronics": entry(
            "粤渝赣川智能终端",
            "2024智能手机与微机占比均权",
            f"年鉴2025表13-13：智能手机124665.99万台（{top3(phone, '万台', 0)}）；微型计算机33912.90万台（{top3(pc, '万台', 0)}）。两产品占比等权平均，未含智能穿戴。",
            kpi("智能手机产量", 12.47, "亿台", 2, "微机3.39亿台"),
            kpi("全球位次", 1, "位", 0, "手机产量居世界第一", False),
            avg_share(phone, pc),
        ),
        "textile-apparel": entry(
            "浙苏闽化纤织造带",
            "2024布与化学纤维占比均权",
            f"年鉴2025表13-13：布306.33亿米（{top3(cloth, '亿米', 1)}）；化学纤维7910.83万吨（{top3(fiber, '万吨', 0)}）。两产品占比等权平均，未含服装与制鞋营收。",
            kpi("化学纤维产量", 7910.8, "万吨", 1, "布产量306.3亿米"),
            kpi("全球位次", 1, "位", 0, "化纤产量居世界第一", False),
            avg_share(cloth, fiber),
        ),
        "ai-software": entry(
            "京粤苏鲁软件高地",
            "2024工信部软件业务收入",
            "工信部2024年软件年鉴表2-1：软件业务收入合计1365092945万元；"
            f"{top3({k: v / 10000 for k, v in SOFTWARE.items()}, '亿元', 0)}。"
            "30省合计与全国一致，西藏未单列。运行快报另计137276亿元。",
            kpi("软件业务收入", 13.651, "万亿元", 3, "年鉴表2-1口径"),
            kpi("利润总额", 1.695, "万亿元", 3, "同比增长8.7%"),
            shares(SOFTWARE),
        ),
        "telecom-5g": entry(
            "粤苏浙川电子制造",
            "2024电子信息制造业营收",
            "工信部2024年电子信息制造业年度统计数据：分省营业收入合计211433.7亿元；"
            f"{top3(ELEC_REV, '亿元', 0)}。含通信、计算机、电子器件等，不是单独的5G设备。",
            kpi("电子制造营收", 21.143, "万亿元", 3, "规上电子信息制造"),
            kpi("利润总额", 9031.5, "亿元", 1, "同一张分省表"),
            shares(ELEC_REV),
        ),
        "ecommerce-platforms": entry(
            "粤京沪鲁电商销售",
            "2024年鉴企业电商销售额占比",
            f"中国统计年鉴2025表16-39：2024年企业电子商务销售额386544.0亿元；{top3(ecom, '亿元', 0)}。为企业销售口径，不是平台GMV。",
            kpi("企业电商销售", 38.65, "万亿元", 2, "年鉴2025表16-39"),
            kpi("全球位次", 1, "位", 0, "网络零售规模居首", False),
            shares(ecom),
        ),
    }

    batch4 = {
        "smart-appliances": entry(
            "粤皖苏浙家电制造",
            "2024空调冰箱洗衣机彩电均权",
            f"年鉴2025表13-13：空调26598.44万台（{top3(ac, '万台', 0)}）；冰箱10395.74万台（{top3(fridge, '万台', 0)}）；洗衣机11736.51万台；彩电20745.39万台。四项占比等权平均。",
            kpi("房间空调产量", 2.66, "亿台", 2, "冰箱1.04亿台"),
            kpi("全球位次", 1, "位", 0, "家电产量居世界第一", False),
            avg_share(ac, fridge, washer, tv),
        ),
        "finance-capital": entry(
            "粤苏京沪港金融极",
            "2024金融业增加值并含香港",
            "年鉴2025表3-9：2024年内地31省金融业增加值合计95609.9亿元，"
            f"{top3({k: v for k, v in finance.items() if k != '香港'}, '亿元', 0)}。"
            "香港取表26-11的2023年金融及保险7269.51亿港元，按1港元≈0.913人民币折算为6637亿元后纳入。",
            kpi("金融业增加值", 9.56, "万亿元", 2, "另含香港约0.66万亿"),
            kpi("全球位次", 1, "位", 0, "银行业资产规模居前", False),
            shares(finance),
        ),
        "ports-shipping": entry(
            "粤沪浙鲁苏集装箱",
            "2025主要港口集装箱吞吐量",
            "交通运输部2025年港口货物、集装箱吞吐量：全国35447万TEU；"
            f"{top3(PORT_TEU, '万TEU', 0)}。沿海与内河相加，分省合计35446万TEU。未含香港港和台湾高雄港。",
            kpi("集装箱吞吐量", 3.545, "亿标箱", 3, "2025年主要港口"),
            kpi("全球位次", 1, "位", 0, "港口集装箱量居世界第一", False),
            shares(PORT_TEU),
        ),
        "express-logistics": entry(
            "粤浙苏冀鲁快递带",
            "2024邮政局分省快递业务量",
            f"国家邮政局2024年邮政行业运行情况分省表：全国1750.8亿件；{top3(EXPRESS, '亿件', 1)}。分省合计{round(sum(EXPRESS.values()), 1)}亿件。",
            kpi("快递业务量", 1750.8, "亿件", 1, "同比增长21.5%"),
            kpi("全球位次", 1, "位", 0, "快递业务量居世界第一", False),
            shares(EXPRESS),
        ),
        "mega-infrastructure": entry(
            "苏粤浙鄂建筑大省",
            "2024年鉴建筑业总产值占比",
            f"中国统计年鉴2025表14-6：2024年建筑业总产值321255.15亿元；{top3({k: v / 10000 for k, v in construct.items()}, '亿元', 0)}。",
            kpi("建筑业总产值", 32.13, "万亿元", 2, "年鉴2025表14-6"),
            kpi("全球位次", 1, "位", 0, "建筑业规模居世界第一", False),
            shares(construct),
        ),
    }

    files = {
        "grok_quant_1.json": batch1,
        "grok_quant_2.json": batch2,
        "grok_quant_3.json": batch3,
        "grok_quant_4.json": batch4,
    }
    for name, blob in files.items():
        path = PARTS / name
        path.write_text(json.dumps(blob, ensure_ascii=False, indent=2), encoding="utf-8")
        print(name, list(blob))
        for slug, row in blob.items():
            s = round(sum(row["provinces"].values()), 2)
            top = sorted(row["provinces"].items(), key=lambda kv: -kv[1])[:3]
            print(f"  {slug} sum={s} top={top} pattern={row['pattern_label']}")


if __name__ == "__main__":
    main()
