"""Transcribe and reconcile the provincial panels in NBS 2025 tables 12-3/12-15."""
import json
from pathlib import Path

PARTS = Path(__file__).resolve().parent / 'parts'
CODES = 'BJ TJ HE SX NM LN JL HL SH JS ZJ AH FJ JX SD HA HB HN GD GX HI CQ SC GZ YN XZ SN GS QH NX XJ'.split()
DATA = {
    'livestock_output': (38726.5, '亿元', '03', [41.6,143.4,2374.8,664.6,1938.6,1664.1,1344.1,1513.8,50.1,1239.1,410.1,1764.4,1099.8,1034.6,2948.5,2609.9,1986.4,2301.7,1735.8,1567.2,317.2,761.3,2977.4,922.2,1869.2,195.1,805.3,711.7,260.4,370.0,1122.0]),
    'aquatic_output': (7357.6, '万吨', '15', [7.1,29.9,118.0,5.8,11.6,535.9,26.6,81.4,22.0,536.1,649.5,261.2,924.7,303.3,952.7,100.4,546.4,299.1,966.4,388.7,181.4,61.2,187.2,29.5,72.0,0.1,18.7,1.7,1.9,17.9,19.3]),
}


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    raw_path = PARTS / 'codex_raw_2024.json'
    raw = json.loads(raw_path.read_text(encoding='utf-8'))
    patch_path = PARTS / 'codex_quant.json'
    patch = json.loads(patch_path.read_text(encoding='utf-8'))
    for key, (national, unit, table, values) in DATA.items():
        assert len(values) == 31
        delta = round(sum(values) - national, 3)
        print(key, 'national', national, 'province sum', round(sum(values), 3), 'difference', delta)
        # Values are printed to one decimal place. Fish can include central reporting units.
        assert abs(delta) < (20 if key == 'livestock_output' else 1.6), delta
        raw[key] = {'year': 2024, 'national_total': national, 'unit': unit,
                    'values': dict(zip(CODES, values)), 'province_sum': round(sum(values), 3),
                    'sum_difference': delta, 'status': 'verified_component',
                    'source_title': f'中国统计年鉴2025 表12-{int(table)} 分省面板',
                    'source_url': f'https://www.stats.gov.cn/sj/ndsj/2025/html/C12-{table}.jpg',
                    'local_source': f'codex_sources/nbs_C12_{int(table)}.jpg'}
    livestock = raw['livestock_output']
    patch['livestock-dairy'] = {
        'pattern_label': '川鲁豫冀湘畜牧主产', 'metric_label': '2024年鉴31省畜牧产值构成',
        'source_ref': '国家统计局《中国统计年鉴2025》表12-3下半段2024年分省畜牧业总产值；全国行38726.5亿元，31省合计38744.4亿元，相差17.9亿元，未解释为舍入。地图分母明确采用31省合计；四川2977.4、山东2948.5、河南2609.9亿元。按当年价格；非乳品加工营收。 https://www.stats.gov.cn/sj/ndsj/2025/html/C12-03.jpg',
        'scale_kpi': {'label':'畜牧业总产值','value':38726.5,'unit':'亿元','is_float':True,'decimals':1,'sub':'2024年当年价格'},
        'global_kpi': {'label':'产值同比指数','value':101.3,'unit':'','is_float':True,'decimals':1,'sub':'可比价格上年为100'},
        'share_basis':'sum_of_31_provinces',
        'provinces': {c:v/sum(livestock['values'].values())*100 for c,v in livestock['values'].items()},
    }
    # Do not distribute an unexplained national/province residual across provinces.
    fish = raw['aquatic_output']
    if abs(fish['sum_difference']) <= 1.6:
        patch['marine-fishery'] = {
            'pattern_label':'粤鲁闽浙水产主产带','metric_label':'2024年鉴分省水产品总产量',
            'source_ref':'国家统计局《中国统计年鉴2025》表12-15下半段2024年分省水产品总产量；全国7357.6万吨；广东966.4、山东952.7、福建924.7万吨。含海水与淡水、捕捞与养殖；分省舍入差额保留。 https://www.stats.gov.cn/sj/ndsj/2025/html/C12-15.jpg',
            'scale_kpi':{'label':'水产品总产量','value':7357.6,'unit':'万吨','is_float':True,'decimals':1,'sub':'2024年海淡水合计'},
            'global_kpi':{'label':'养殖产量合计','value':6060.0,'unit':'万吨','is_float':True,'decimals':1,'sub':'海水2527.6淡水3532.4'},
            'share_basis':'national_total','provinces':{c:v/7357.6*100 for c,v in fish['values'].items()},
        }
    write(raw_path, raw)
    write(patch_path, patch)


if __name__ == '__main__':
    main()
