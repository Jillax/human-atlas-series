"""Rebuild supplementary evidence from saved, public primary-source tables."""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PARTS = ROOT / 'scripts' / 'parts'
SOURCES = PARTS / 'codex_sources'


def dump(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    table = pd.read_excel(SOURCES / 'henan_2025_2705.xls', header=None)
    names = '北京 天津 河北 山西 内蒙古 辽宁 吉林 黑龙江 上海 江苏 浙江 安徽 福建 江西 山东 河南 湖北 湖南 广东 广西 海南 重庆 四川 贵州 云南 西藏 陕西 甘肃 青海 宁夏 新疆'.split()
    codes = 'BJ TJ HE SX NM LN JL HL SH JS ZJ AH FJ JX SD HA HB HN GD GX HI CQ SC GZ YN XZ SN GS QH NX XJ'.split()
    code_by_name = dict(zip(names, codes))
    rows = {str(row[0]).strip(): row for _, row in table.iterrows() if str(row[0]).strip() in names + ['全国']}
    assert len(rows) == 32
    raw_path = PARTS / 'codex_raw_2024.json'
    raw = json.loads(raw_path.read_text(encoding='utf-8')) if raw_path.exists() else {}
    for key, col in [('oil_crops', 4), ('fruit_including_melons', 5), ('meat', 6), ('milk', 7)]:
        values = {code_by_name[name]: float(rows[name][col]) for name in names}
        total = float(rows['全国'][col])
        delta = round(sum(values.values()) - total, 4)
        assert abs(delta) < .2, (key, delta)
        raw[key] = {
            'year': 2024, 'unit': '万吨', 'national_total': total,
            'province_sum': round(sum(values.values()), 4), 'sum_difference': delta,
            'values': values,
            'source_title': '河南统计年鉴2025 表27-5 全国及各省区市主要农产品产量(2024年)',
            'source_url': 'https://oss.henan.gov.cn/sbgt-wztipt/attachment/hntjj/hntj/lib/tjnj/2025/zk/html/2705.xls',
            'local_source': 'codex_sources/henan_2025_2705.xls',
            'status': 'verified_component',
            'limitations': '仅为对应子指标；不得据此宣称复合产业已经全部核验。奶类不等同于牛奶；水果包括果用瓜。',
        }

    # Visually transcribed from CTMA report table 2, saved images ctma_4/5.jpg.
    tea = dict(zip('JS ZJ AH FJ JX SD HA HB HN GD GX HI CQ SC GZ YN XZ SN GS'.split(),
                   [10701,206500,180700,500064,83428,40600,110033,371756,285500,160160,125477,1200,54300,397550,377900,463700,217,127452,1900]))
    assert sum(tea.values()) == 3499138
    raw['dry_tea'] = {
        'year': 2024, 'unit': '吨', 'national_total': 3499138, 'province_sum': sum(tea.values()),
        'sum_difference': 0, 'values': tea,
        'source_title': '中国茶叶流通协会《2024年度中国茶叶产销形势分析报告》表2',
        'source_url': 'https://www.ctma.com.cn/zhuanyebaogao/82470.html',
        'local_source': ['codex_sources/ctma_4.jpg', 'codex_sources/ctma_5.jpg'],
        'status': 'verified_component',
        'limitations': '协会独立调查干毛茶产量；与国家统计局茶叶产量口径不同，不覆盖其他特色经济作物。',
    }
    forest_values = dict(zip(codes, [1659321,206385,16238333,7157242,10131748,7323939,20748089,14381503,2571247,51322325,66109140,61999289,81210660,71307361,67034976,24609887,57513802,58487174,94158435,106928132,6637252,17805387,58052921,46540400,56265043,1530932,18253042,5823789,2603788,2139924,12348576]))
    forest_total = 1049619651
    # Source rounds to whole ten-thousand yuan; reporting units differ by 1.
    assert abs(sum(forest_values.values()) + 519610 - forest_total) <= 1
    raw['forest_grass_industry_output'] = {
        'year': 2024, 'unit': '万元', 'national_total': forest_total,
        'province_sum': sum(forest_values.values()), 'sum_difference': sum(forest_values.values()) - forest_total,
        'values': forest_values, 'unallocated_reporting_unit': {'大兴安岭': 519610},
        'source_title': '中国林业和草原统计年鉴2024 各地区林草产业总产值(一) 印刷页12',
        'source_url': 'https://www.forestry.gov.cn/u/cms/www/202609/08143845d8xm.pdf',
        'local_source': 'codex_sources/forestry_2024.pdf', 'status': 'verified_component',
        'limitations': '林草全产业总产值；大兴安岭是原表独立报送单位，未擅自并入黑龙江或内蒙古。',
    }
    nuclear_plants = {
        '秦山': ('ZJ', [25.43]), '大亚湾': ('GD', [62.09,86.55]),
        '秦山第二': ('ZJ', [54.33,58.45,54.93,55.04]),
        '岭澳': ('GD', [82.98,78.04,85.41,83.75]),
        '秦山第三': ('ZJ', [62.82,57.75]),
        '田湾': ('JS', [78.57,80.07,84.64,92.83,91.18,90.34]),
        '红沿河': ('LN', [83.50,81.27,83.75,95.44,84.19,85.58]),
        '宁德': ('FJ', [88.45,79.49,87.96,92.56]),
        '福清': ('FJ', [81.18,83.39,84.77,31.57,89.68,90.87]),
        '阳江': ('GD', [82.78,93.54,86.81,86.71,95.55,86.82]),
        '方家山': ('ZJ', [94.25,84.44]), '三门': ('ZJ', [101.95,105.95]),
        '海阳': ('SD', [97.95,93.12]), '台山': ('GD', [136.10,107.39]),
        '昌江': ('HI', [49.00,47.77]), '防城港': ('GX', [81.69,86.74,74.36,62.28]),
        '石岛湾高温气冷堆': ('SD', [2.72]),
    }
    nuclear = {}
    for code, units in nuclear_plants.values():
        nuclear[code] = round(nuclear.get(code, 0) + sum(units), 2)
    assert abs(sum(nuclear.values()) - 4446.77) < .1
    raw['nuclear_generation'] = {
        'year': 2024, 'unit': '亿千瓦时', 'national_total': 4446.77,
        'province_sum': round(sum(nuclear.values()), 2),
        'sum_difference': round(sum(nuclear.values()) - 4446.77, 2),
        'values': nuclear, 'plants': nuclear_plants,
        'source_title': '中国核能行业协会 全国核电运行情况(2024年1—12月) 表3，按电厂所在地汇总',
        'source_url': 'https://www.china-nea.cn/site/content/48480.html',
        'local_source': ['codex_sources/nuclear_1.jpg', 'codex_sources/nuclear_2.jpg'],
        'status': 'verified_component',
        'limitations': '原表国核示范工程发电量暂缺；漳州1号2025年商运未列入表3。仅为协会报告所列机组，不代表特高压装备制造。',
    }
    dump(PARTS / 'codex_raw_2024.json', raw)
    patch_path = PARTS / 'codex_quant.json'
    patch = json.loads(patch_path.read_text(encoding='utf-8')) if patch_path.exists() else {}
    patch['tea-specialty'] = {
        'pattern_label': '闽滇川黔鄂茶叶主产',
        'metric_label': '2024茶叶流通协会干毛茶产量',
        'source_ref': '中国茶叶流通协会《2024年度中国茶叶产销形势分析报告》表2；全国3499138吨，19省合计一致；福建500064吨、云南463700吨、四川397550吨。协会独立调查，仅表示干毛茶，未含其他特色作物。 https://www.ctma.com.cn/zhuanyebaogao/82470.html',
        'scale_kpi': {'label': '干毛茶总产量', 'value': 349.9138, 'unit': '万吨', 'is_float': True, 'decimals': 2, 'sub': '协会2024年调查'},
        'global_kpi': {'label': '同比产量增长', 'value': 4.78, 'unit': '%', 'is_float': True, 'decimals': 2, 'sub': '同口径协会调查'},
        'provinces': {code: value / 3499138 * 100 for code, value in tea.items()},
    }
    patch['forestry-bamboo'] = {
        'pattern_label': '桂粤闽赣林草产业带',
        'metric_label': '2024林草全产业总产值占比',
        'source_ref': '国家林草局《中国林业和草原统计年鉴2024》印刷页12—15，各地区林草产业总产值；全国1049619651万元；广西106928132万元、广东94158435万元、福建81210660万元。31省加独立报送的大兴安岭519610万元，与全国相差1万元（舍入）。大兴安岭保留未分配，未归一化放大省份份额。 https://www.forestry.gov.cn/u/cms/www/202609/08143845d8xm.pdf',
        'scale_kpi': {'label': '林草产业总值', 'value': forest_total / 1e8, 'unit': '万亿元', 'is_float': True, 'decimals': 3, 'sub': '2024年现行价格'},
        'global_kpi': {'label': '第一产区份额', 'value': forest_values['GX']/forest_total*100, 'unit': '%', 'is_float': True, 'decimals': 2, 'sub': '广西占全国林草产值'},
        'share_basis': 'national_total',
        'unallocated_share': 519610 / forest_total * 100,
        'provinces': {code: value / forest_total * 100 for code, value in forest_values.items()},
    }
    dump(patch_path, patch)
    print('Saved', len(raw), 'primary-source provincial datasets.')
    for key, block in raw.items():
        print(key, block['province_sum'], block['national_total'], block['sum_difference'])


if __name__ == '__main__':
    main()
