"""Integrate verified official API series; retain unavailable data as missing."""
import json
from pathlib import Path

PARTS = Path(__file__).resolve().parent / 'parts'
API = PARTS / 'codex_sources' / 'nbs_api'
CODE = dict(zip('11 12 13 14 15 21 22 23 31 32 33 34 35 36 37 41 42 43 44 45 46 50 51 52 53 54 61 62 63 64 65'.split(),
                'BJ TJ HE SX NM LN JL HL SH JS ZJ AH FJ JX SD HA HB HN GD GX HI CQ SC GZ YN XZ SN GS QH NX XJ'.split()))
URL = 'https://data.stats.gov.cn/dg/website/page.html#/pc/national/fsYearData'

def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8')

def read_series(filename):
    source = API / filename
    d = json.loads(source.read_text(encoding='utf8'))
    assert d['response']['success']
    assert d['request']['dts'] in [['2024YY'], ['202412MM']]
    rows = [v for a in d['response']['data'] for v in a.get('values', [])]
    vals = {}
    missing = []
    national = None
    for v in rows:
        region = v.get('areaCode', v.get('da', ''))[:2]
        val = v.get('value')
        if val in [None, '', '--']:
            if region in CODE:
                missing.append(CODE[region])
            continue
        if region == '00':
            national = float(val)
        elif region in CODE:
            vals[CODE[region]] = float(val)
    assert national and national > 0
    name = d['indicator'].get('show_name', d['indicator'].get('i_showname'))
    return {'year': 2024, 'indicator_name': name, 'national_total': national,
            'values': vals, 'missing_provinces': missing,
            'province_sum': round(sum(vals.values()), 6),
            'sum_difference': round(sum(vals.values()) - national, 6),
            'status': 'verified_component', 'source_title': '国家统计局国家数据新版官方接口',
            'source_url': URL, 'local_source': 'codex_sources/nbs_api/' + filename,
            'request': d['request']}

def kpi(label, value, unit, sub, decimals=2):
    return {'label': label, 'value': value, 'unit': unit,
            'is_float': True, 'decimals': decimals, 'sub': sub}

def main():
    raw = json.loads((PARTS/'codex_raw_2024.json').read_text(encoding='utf8'))
    patch = json.loads((PARTS/'codex_quant.json').read_text(encoding='utf8'))
    files = {
        'vegetables': 'data_7cf01621a91a468f92725377b4a0d15c.json',
        'fruit_including_melons_api': 'data_edf4e99559c0411fab1a8af0319d5c63.json',
        'crude_oil': 'data_5051592ecc8f447daf063f00d582ac41.json',
        'natural_gas': 'data_6c5258edb5724a4498b46e1150d1f544.json',
        'crude_refining': 'monthly_1a046c843877416fa9e35709b75ef33c.json',
        'civil_steel_ships': 'monthly_f14411b76ea84a318a0bac9e8442cfd1.json',
        'railway_locomotives': 'monthly_a830edf9fbe24e91aadeb94c3373e053.json',
        'electrical_instruments': 'monthly_557d1782670e4cffa1df8df54eff128f.json',
        'wind_generation': 'monthly_b16dedabaac543a990bd9fd16f581f47.json',
    }
    for key, filename in files.items():
        raw[key] = read_series(filename)
        print(key, 'province sum', raw[key]['province_sum'], 'national', raw[key]['national_total'],
              'missing', raw[key]['missing_provinces'])
    v, f = raw['vegetables'], raw['fruit_including_melons_api']
    assert len(v['values']) == len(f['values']) == 31
    assert abs(v['sum_difference']) < 0.2 and abs(f['sum_difference']) < 0.2
    total = v['national_total'] + f['national_total']
    shares = {c: (v['values'][c] + f['values'][c])/total*100 for c in CODE.values()}
    patch['vegetables-fruits'] = {
        'pattern_label': '鲁豫桂冀果蔬主产带',
        'metric_label': '2024年蔬菜水果合计产量占比',
        'source_ref': '国家统计局国家数据官方接口2024年分省年度数据：蔬菜86113.98万吨、水果33965.81万吨（含果用瓜），二者直接相加，单位一致；31省齐全，合计与全国行舍入差0.04万吨。山东、河南、广西分别为' +
                      '、'.join(str(round(v['values'][c]+f['values'][c], 2)) for c in ['SD','HA','GX']) +
                      '万吨。地图反映作物产量，设施种植与露地种植均在内，不是设施农业产值。 ' + URL,
        'scale_kpi': kpi('蔬菜水果产量', round(total/10000, 4), '亿吨', '2024年含果用瓜', 2),
        'global_kpi': kpi('全国蔬菜产量', v['national_total']/10000, '亿吨', '同年官方统计', 2),
        'share_basis': 'national_total', 'provinces': shares,
    }
    oil, gas, refining = [raw[k] for k in ['crude_oil', 'natural_gas', 'crude_refining']]
    for series in [oil, gas, refining]:
        assert abs(series['sum_difference']) < 2.0
    # A declared geographical index, not a fabricated aggregate physical quantity or revenue.
    weights = {'crude_oil': 1/3, 'natural_gas': 1/3, 'crude_refining': 1/3}
    shares = {c: sum(raw[k]['values'].get(c, 0)/raw[k]['national_total']*100*w
                     for k,w in weights.items()) for c in CODE.values()}
    patch['oil-gas'] = {
        'pattern_label': '开采西北炼化沿海',
        'metric_label': '2024原油天然气炼油三项等权指数',
        'source_ref': '国家统计局国家数据：2024年原油21289.09万吨、天然气2464.51亿立方米；2024年12月原油加工累计70843.4万吨。先分别除以各自全国量，再按1/3、1/3、1/3等权相加；权重为本项目明确设置，不是官方综合占比、油气当量或产值。原始分省空白保留，未把无披露写成零产量；未分配舍入差不摊给各省。山东炼油12567.2、浙江7365.7、广东8650.5万吨。 ' + URL,
        'scale_kpi': kpi('全国原油加工', 70843.4/10000, '亿吨', '2024年规上累计产量', 2),
        'global_kpi': kpi('天然气总产量', 2464.51, '亿方', '2024年分省年度口径', 1),
        'share_basis': 'national_total', 'provinces': shares,
        'composite_method': {'kind':'equal_weight_normalized_output', 'weights': weights,
                             'official_aggregate':False},
    }
    write(PARTS/'codex_raw_2024.json', raw)
    write(PARTS/'codex_quant.json', patch)

if __name__ == '__main__':
    main()
