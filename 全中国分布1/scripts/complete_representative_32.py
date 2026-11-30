"""Rebuild the 32 supplements from cached, traceable 2024 observations.

Company samples describe registration/head-office geography, not factory output.
Every selected issuer, source amount and conversion is retained in the audit file.
"""
import collections
import json
import re
import shutil
from pathlib import Path

from bs4 import BeautifulSoup
from catalog_60 import PROVINCE_META, INDUSTRIES_60

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / 'scripts/parts'
SRC = PARTS / 'codex_sources/listed_samples'
DATE = '2026-11-28'
FIN_URL = 'https://datacenter-web.eastmoney.com/api/data/v1/get'
PROFILE_URL = 'https://datacenter.eastmoney.com/securities/api/data/v1/get'
FX_URLS = ['https://www.stats.gov.cn/sj/ndsj/2025/html/C18-09.jpg',
           'https://www.stats.gov.cn/sj/ndsj/2025/html/C28-23.jpg']
HKD_CNY = .9127
USD_CNY = 7.1217
TWD_CNY = USD_CNY / 32.11


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


data = read(SRC / 'merged.json')
province_codes = {v[1]: k for k, v in PROVINCE_META.items()}
companies = []
excluded = collections.Counter()
for code, p in data['profiles'].items():
    a = data['annual'].get(code)
    if not a or (p.get('LISTING_DATE') or '9999')[:10] > '2024-12-31':
        excluded['no_2024_report_or_listed_after_2024'] += 1
        continue
    value = a.get('TOTAL_OPERATE_INCOME')
    if value is None or value < 0:
        excluded['missing_or_negative_revenue'] += 1
        continue
    assert a['REPORTDATE'].startswith('2024-12-31'), code
    prov = province_codes.get(p.get('PROVINCE'))
    if not prov:
        excluded['unmapped_registration_province'] += 1
        continue
    companies.append(dict(p, province_code=prov, revenue_cny=float(value),
                          financial_record=a))


def by2(*names):
    return lambda x: x.get('BOARD_NAME_2LEVEL') in names


def by3(*names):
    return lambda x: x.get('BOARD_NAME_3LEVEL') in names


def csrc(*names):
    return lambda x: (x.get('CSRC_INDUSTRY_NAME') or '').split('-', 1)[-1] in names


def codes(*selected):
    return lambda x: x['SECURITY_CODE'] in selected


def either(*predicates):
    return lambda x: any(f(x) for f in predicates)


# Classifications and registration addresses are the collection-date snapshot.
# Codes make narrower composite samples reproducible without fuzzy concepts.
RULES = {
    'rare-earth-minerals': ('稀土、锂、钨上市企业', by3('稀土', '锂', '钨'), '三级行业=稀土、锂、钨'),
    'solar-pv': ('光伏设备上市企业', by2('光伏设备'), '二级行业=光伏设备'),
    'aluminum-copper': ('铜铝上市企业', by3('铜', '铝'), '三级行业=铜、铝'),
    'lithium-battery': ('锂电池上市企业', by3('锂电池'), '三级行业=锂电池；不含电池化学品'),
    'advanced-materials': ('膜材树脂及碳纤维上市企业', either(by3('膜材料', '合成树脂', '改性塑料'), codes('300777', '300699', '688295')), '三级行业=膜材料、合成树脂、改性塑料，另选中简科技、光威复材、中复神鹰三家碳纤维企业'),
    'rubber-tires': ('橡胶塑料制品上市企业', csrc('橡胶和塑料制品业'), '证监会行业=橡胶和塑料制品业；包括塑料制品'),
    'construction-machinery': ('工程机械上市企业', by2('工程机械'), '二级行业=工程机械'),
    'industrial-robotics': ('机器人上市企业', by3('机器人'), '三级行业=机器人；包括产业链部件企业'),
    'laser-additive': ('激光及增材设备上市企业', either(by3('激光设备'), codes('688333', '688433')), '三级行业=激光设备，另选铂力特、华曙高科；均按企业全部营收'),
    'general-machinery': ('通用设备上市企业', csrc('通用设备制造业'), '证监会行业=通用设备制造业'),
    'auto-parts-adas': ('汽车零部件上市企业', by2('汽车零部件'), '二级行业=汽车零部件；不能单独表示智能驾驶业务'),
    'aviation-c919': ('航空装备上市企业', by2('航空装备Ⅱ'), '二级行业=航空装备Ⅱ；军民用混合，不能单独表示C919产业链'),
    'commercial-space': ('卫星制造应用上市企业', codes('600118', '601698', '688066', '688568', '300053', '688523'), '明确选取中国卫星、中国卫通、航天宏图、中科星图、航宇微、航天环宇；全部营收包含非商业航天业务'),
    'uav-low-altitude': ('无人机整机上市企业', codes('002389', '688297', '688070', '688287'), '候选为航天彩虹、中无人机、纵横股份、观典防务；按可取得年报和公司资料筛选，实际纳入前三家，观典防务未匹配到有效资料；军民用混合，使用全部营收'),
    'semiconductors': ('半导体上市企业', by2('半导体'), 'A股二级行业=半导体；台湾上市、上柜半導體業公司另表加入'),
    'display-opto': ('光学光电上市企业', by2('光学光电子'), 'A股二级行业=光学光电子；台湾上市、上柜光電業公司另表加入；两地行业边界存在差异'),
    'compute-east-west': ('数据中心相关上市企业', codes('603881', '300383', '300738', '300442', '600845', '002335', '300846', '603887', '300895', '600589'), '明确选取数据港、光环新网、奥飞数据、润泽科技、宝信软件、科华数据、首都在线、城地香江、铜牛信息、广东榕泰；全部营收并非IDC分部营收，注册地不能代表机房位置或算力规模'),
    'furniture-home': ('家具制造上市企业', csrc('家具制造业'), '证监会行业=家具制造业'),
    'smallgoods-toys': ('文娱用品及文创上市企业', either(by2('文娱用品'), codes('300640')), '二级行业=文娱用品，另选德艺文创；包含文具、玩具、乐器及体育用品，只是小商品玩具的代表性子集'),
    'food-beverages': ('食品饮料加工上市企业', csrc('农副食品加工业', '食品制造业', '酒、饮料和精制茶制造业'), '证监会行业=农副食品加工业、食品制造业、酒饮料精制茶制造业'),
    'baijiu-brewing': ('酒类酿造上市企业', by2('白酒Ⅱ', '非白酒'), '二级行业=白酒Ⅱ、非白酒'),
    'biopharma': ('化学制药及生物制品上市企业', by2('化学制药', '生物制品'), '二级行业=化学制药、生物制品；含原料药及仿制药，不能单独表示创新药'),
    'tcm-herbs': ('中药上市企业', by2('中药Ⅱ'), '二级行业=中药Ⅱ；企业营收不能单独表示药材种植产量'),
    'medical-devices': ('医疗器械上市企业', by2('医疗器械'), '二级行业=医疗器械'),
    'expo-dutyfree': ('会展旅游零售企业及分部', either(by3('会展服务'), by2('旅游零售Ⅱ')), 'A股三级行业=会展服务或二级行业=旅游零售Ⅱ；香港加入笔克远东，澳门加入金沙中国购物中心及会议渡轮零售其他分部'),
    'culture-tourism': ('旅游酒店企业及分部', by2('旅游及景区', '酒店餐饮'), 'A股二级行业=旅游及景区、酒店餐饮；香港加入香港上海大酒店；澳门加入金沙中国非博彩分部'),
    'film-gaming': ('影视院线及游戏上市企业', by2('影视院线', '游戏Ⅱ'), '二级行业=影视院线、游戏Ⅱ'),
}


def taiwan_rows(industry):
    rows = {}
    for market in ['sii', 'otc']:
        path = SRC / f'taiwan_{market}_202412.html'
        soup = BeautifulSoup(path.read_text(encoding='big5', errors='replace'), 'html.parser')
        for tr in soup.find_all('tr'):
            td = tr.find_all('td', recursive=False)
            if len(td) != 11 or not re.fullmatch(r'\d{4}', td[0].get_text(strip=True)):
                continue
            table = tr.find_parent('table')
            heading = table.find_previous('th', string=re.compile('產業別：'))
            if not heading or heading.get_text(strip=True) != '產業別：' + industry:
                continue
            code = td[0].get_text(strip=True)
            twd_thousand = float(td[7].get_text(strip=True).replace(',', ''))
            assert code not in rows, (market, code)
            rows[code] = {'code': code, 'name': td[1].get_text(strip=True),
                          'province_code': 'TW', 'original_value': twd_thousand,
                          'original_unit': '千元新台币', 'revenue_cny': twd_thousand * 1000 * TWD_CNY,
                          'market': market, 'industry': industry,
                          'source_url': f'https://mopsov.twse.com.tw/nas/t21/{market}/t21sc03_113_12_0.html',
                          'period': '2024年12月表当月累计营收（全年、月报口径）'}
    assert len(rows) > 30, (industry, len(rows))
    return list(rows.values())


HK_REPORT = 'https://www.hshgroup.com/-/media/files/hsh/investors/financial-results/2024/hsh-website-announcement-english.pdf'
PICO_REPORT = 'https://www.hkexnews.hk/listedco/listconews/sehk/2025/0219/2025021900329.pdf'
MO_REPORT = 'https://www.hkexnews.hk/listedco/listconews/sehk/2025/0326/2025032600392_c.pdf'


def foreign(code, name, prov, value, currency, source, note):
    return dict(code=code, name=name, province_code=prov, original_value=value,
                original_unit=currency, revenue_cny=value * {'HKD': HKD_CNY, 'USD': USD_CNY}[currency],
                source_url=source, period=note)


def kpi(label, value, unit, sub):
    integer = unit in ['个', '辆']
    return dict(label=label, value=value, unit=unit, is_float=not integer, decimals=0 if integer else 1, sub=sub)


audit = {'as_of': DATE, 'authorization': '用户接受可追溯的代表性指标并同步写明口径',
         'method': '上市样本份额=各地所选企业或明确分部2024营收之和/本项全部所选营收；非全行业全国份额。A股按采集时注册地，港澳按经营总部或主要经营地归集；合并营收包含异地、境外经营且可能存在上市母子公司重复。未出现的省份表示未观测到样本，不等于产业为零。',
         'classification_date': DATE, 'financial_year': 2024, 'eligible_a_share_count': len(companies),
         'excluded_profile_counts': dict(excluded), 'fx': {'HKD_CNY': HKD_CNY, 'USD_CNY': USD_CNY, 'TWD_CNY': TWD_CNY, 'sources': FX_URLS},
         'entries': {}}
patch = {}
for slug, (label, predicate, rule) in RULES.items():
    selected = [x for x in companies if predicate(x)]
    assert selected, (slug, rule)
    records = [{'code': x['SECURITY_CODE'], 'name': x['SECURITY_NAME_ABBR'],
                'province_code': x['province_code'], 'original_value': x['revenue_cny'],
                'original_unit': '人民币元', 'revenue_cny': x['revenue_cny'],
                'source_url': FIN_URL, 'profile_source_url': PROFILE_URL,
                'registration_address': x.get('REG_ADDRESS'),
                'classification': [x.get('CSRC_INDUSTRY_NAME'), x.get('BOARD_NAME_2LEVEL'), x.get('BOARD_NAME_3LEVEL')],
                'annual_report_notice_date': x['financial_record'].get('NOTICE_DATE'),
                'period': '2024年12月31日年报'} for x in selected]
    notes = ''
    if slug in ['semiconductors', 'display-opto']:
        records += taiwan_rows('半導體業' if slug == 'semiconductors' else '光電業')
        notes += ' 台湾使用上市及上柜公司2024年12月累计营收，月报与A股年报口径略异；新台币以2024年平均汇率折算。'
    if slug == 'expo-dutyfree':
        records += [foreign('00752.HK', '笔克远东', 'HK', 6327e6, 'HKD', PICO_REPORT, '截至2024-10-31财年，按年报摘要百万港元精度'),
                    foreign('01928.HK:selected', '金沙中国购物中心及会议渡轮零售其他分部', 'MO', (493+207)*1e6, 'USD', MO_REPORT, '2024年年报印刷第38页，百万美元；相关分部合计，含非会展项目')]
        notes += ' 港为笔克远东截至2024年10月31日财年；澳为金沙中国购物中心493百万美元、会议渡轮零售其他207百万美元之和。样本混合公司及相关分部，包含非会展收入，仅是旅游零售相关经营规模代理。'
    if slug == 'culture-tourism':
        records += [foreign('00045.HK', '香港上海大酒店', 'HK', 10290e6, 'HKD', HK_REPORT, '2024年合并收入，百万港元'),
                    foreign('01928.HK:noncasino', '金沙中国非博彩分部', 'MO', (774+493+260+207)*1e6, 'USD', MO_REPORT, '2024年客房774、购物493、餐饮260、会议渡轮零售其他207百万美元合计')]
        notes += ' 港为香港上海大酒店合并收入，包含住宅销售等非酒店收入；澳为金沙中国四类非博彩分部收入1734百万美元。包含零售餐饮，样本混合公司及相关分部。'
    vals = collections.defaultdict(float)
    for r in records:
        vals[r['province_code']] += r['revenue_cny']
    total = sum(vals.values())
    shares = {k: v / total * 100 for k, v in vals.items() if v > 0}
    leaders = sorted(shares, key=shares.get, reverse=True)
    method = audit['method'] + ' 筛选：' + rule + '。' + notes
    source = ('东方财富年报数据及公司资料公开接口（采集2026-11-28，2024年报；上市日期不晚于2024-12-31）；本地逐企业凭据 scripts/parts/codex_representative_audit_2024.json。' + method + ' ' + FIN_URL + ' ' + PROFILE_URL)
    extra_urls = sorted({r['source_url'] for r in records if r['source_url'] != FIN_URL})
    source += ' ' + ' '.join(extra_urls + (FX_URLS if extra_urls else []))
    narrative = ('本图以' + label + '为代表性样本，按2026年11月采集时注册地或经营总部归集2024年营收。' +
                 '样本中' + '、'.join(PROVINCE_META[k][1] for k in leaders[:3]) + '居前，前三地合计' + f'{sum(shares[k] for k in leaders[:3]):.1f}%。' +
                 '企业跨省及境外收入仍归入注册地或总部，不能据此判断当地工厂产量。')
    patch[slug] = {'pattern_label': ''.join(PROVINCE_META[k][2] for k in leaders[:3]) + '样本营收居前',
                   'metric_label': f'2024样本营收·现注册地及总部（{len(records)}项）',
                   'source_ref': source, 'source_status': 'representative_listed_sample',
                   'metric_scope': label, 'scope_note': method, 'share_basis': 'listed_company_sample_revenue',
                   'sample_count': len(records), 'sample_revenue_cny': total,
                   'sample_manifest': 'scripts/parts/codex_representative_audit_2024.json',
                   'chain_summary': {'title': label + ' · 样本口径', 'meta': '来源及企业明细见本地审计表',
                                     'row1_label': '样本前三地', 'row1_items': [PROVINCE_META[k][1] + f' {shares[k]:.1f}%' for k in leaders[:3]],
                                     'row2_label': '统计边界', 'row2_items': ['2024年企业营收', '现注册地及总部归集', '未观测地区不等于产业为零']},
                   'scale_kpi': kpi('样本营收合计', round(total/1e8, 2), '亿元', '合并收入或明示分部；按注册地或总部归集'),
                   'global_kpi': kpi('样本观察值', len(records), '个', f'覆盖{len(shares)}个省级地区；非全行业'),
                   'provinces': shares, 'narrative': narrative,
                   'composite_method': {'type': 'representative_sample', 'description': method}}
    audit['entries'][slug] = {'status': 'representative_listed_sample', 'selection_rule': rule,
                              'scope_note': method, 'sample_count': len(records),
                              'total_cny': total, 'province_values_cny': dict(vals), 'records': records}

raw = read(PARTS / 'codex_raw_2024.json')
OFFICIAL = {
    'wind-power': ('wind_generation', '规模以上工业风力发电量', '亿千瓦时', '仅为风电发电量，不能表示风机整机制造份额。'),
    'nuclear-uhv': ('nuclear_generation', '协会所列核电机组发电量', '亿千瓦时', '按电厂所在地汇总协会表3所列机组，国核示范工程原表暂缺；不包含特高压装备制造。'),
    'shipbuilding-marine': ('civil_steel_ships', '民用钢质船舶产量', '万载重吨', '统计局民用钢质船舶产量口径，不是工信部造船完工量，也不包含全部海工装备。'),
    'high-speed-rail': ('railway_locomotives', '铁路机车产量', '辆', '铁路机车是轨道装备代表性子项，不能表示高速动车组产量。'),
    'instruments-sensors': ('electrical_instruments', '电工仪器仪表产量', '万台', '仅为电工仪器仪表子项，不能表示所有传感器及仪器仪表。'),
}
for slug, (key, name, unit, note) in OFFICIAL.items():
    d = raw[key]
    # Rounding discrepancies smaller than the reporting unit are reconciled by
    # dividing by max(national, province sum), never inventing province values.
    den = max(d['national_total'], sum(d['values'].values()))
    shares = {k: v/den*100 for k,v in d['values'].items() if v>0}
    leaders = sorted(shares, key=shares.get, reverse=True)
    basis = 'observed_reactor_total' if key == 'nuclear_generation' else 'national_total'
    scope = note + ' 空白省份为原表未提供数值，不断言产量为零。全国与分省加总存在尾差时分母取两者较大值；原值保留于原始表。'
    patch[slug] = {'pattern_label': ''.join(PROVINCE_META[k][2] for k in leaders[:3]) + '代表指标居前',
                   'metric_label': '2024代表指标·' + name,
                   'metric_scope': name, 'scope_note': scope, 'source_status': 'representative_official',
                   'source_ref': d['source_title'] + '；' + name + '；' + scope + ' ' + d['source_url'],
                   'share_basis': basis, 'unallocated_share': max(0, 100-sum(shares.values())),
                   'provinces': shares,
                   'scale_kpi': kpi('所列机组合计' if key == 'nuclear_generation' else '全国代表指标', d['national_total'], unit, '2024年；口径见指标说明'),
                   'global_kpi': kpi('有值省份', len(shares), '个', '原表公开数值覆盖'),
                   'chain_summary': {'title': name + ' · 代表性子项', 'meta': '以该指标观察产业区域分布',
                                     'row1_label': '指标前三地', 'row1_items': [PROVINCE_META[k][1] + f' {shares[k]:.1f}%' for k in leaders[:3]],
                                     'row2_label': '统计边界', 'row2_items': ['2024年原表数据', '仅表示所列指标', '完整口径见指标说明']},
                   'narrative': '本图使用' + name + '作为代表性指标。' + note + ' 按该项统计，' + '、'.join(PROVINCE_META[k][1] for k in leaders[:3]) + '居前。',
                   'composite_method': {'type': 'representative_single_indicator', 'description': scope}}
    audit['entries'][slug] = {'status': 'representative_official', 'raw_series_key': key, 'scope_note': scope,
                              'national_total': d['national_total'], 'denominator': den, 'unit': unit,
                              'province_values': d['values'], 'source_url': d['source_url']}

assert len(patch) == 32, len(patch)
old = read(PARTS / 'codex_quant.json')
backup = PARTS / 'codex_quant_before_representative_32.json'
if not backup.exists():
    shutil.copy2(PARTS / 'codex_quant.json', backup)
old.update(patch)
write(PARTS / 'codex_quant.json', old)
write(PARTS / 'codex_representative_audit_2024.json', audit)
write(PARTS / 'codex_completion_32.json', {
    'as_of': DATE, 'completed_count': 32, 'official_representatives': list(OFFICIAL),
    'listed_sample_representatives': list(RULES),
    'entries': [{'slug': s, 'name': next(x['name_zh'] for x in INDUSTRIES_60 if x['slug']==s),
                 'metric': q['metric_label'], 'scope_note': q['scope_note'],
                 'sample_count': q.get('sample_count'), 'source_status': q['source_status']} for s,q in patch.items()]})
for slug, q in patch.items():
    top = sorted(q['provinces'], key=q['provinces'].get, reverse=True)[:3]
    print(slug, q.get('sample_count', 'official'), [(x, round(q['provinces'][x],2)) for x in top])
print('Completed', len(patch), 'representatives; eligible A-share observations', len(companies))
