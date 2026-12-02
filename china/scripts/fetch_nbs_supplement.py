"""Fetch public NBS search results and the official provincial data stream.

The API paths and payload follow the public site's DataPage.js, saved with sources.
"""
import concurrent.futures
import json
import re
from pathlib import Path
import requests

DEST = Path(__file__).resolve().parent / 'parts' / 'codex_sources' / 'nbs_api'
DEST.mkdir(exist_ok=True)
BASE = 'https://data.stats.gov.cn/dg/website/publicrelease/web/external/'
REGIONS = '00 11 12 13 14 15 21 22 23 31 32 33 34 35 36 37 41 42 43 44 45 46 50 51 52 53 54 61 62 63 64 65'.split()

def session():
    s = requests.Session()
    s.trust_env = False
    return s

def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf8')

def search(term):
    path = DEST / ('search_' + term + '.json')
    if path.exists():
        return json.loads(path.read_text(encoding='utf8'))
    r = session().get(BASE + 'query', params={'search': term, 'code': '3', 'pagenum': 1, 'pageSize': 200}, timeout=35)
    r.raise_for_status()
    data = r.json()
    assert data.get('success'), data
    save(path, data)
    return data

def stream(row):
    path = DEST / ('data_' + row['indic_id'] + '.json')
    if path.exists():
        return json.loads(path.read_text(encoding='utf8'))
    body = {'cid': row['treeinfo_globalid'], 'rootId': row['treeinfo_globalid'].split('.')[1],
            'indicatorIds': [row['indic_id']], 'das': [{'text': c, 'value': c + '0'*10} for c in REGIONS],
            'dts': ['2024YY'], 'showType': 3}
    r = session().post(BASE + 'stream/esData', json=body, timeout=45)
    r.raise_for_status()
    data = r.json()
    assert data.get('success'), data
    save(path, {'request': body, 'response': data, 'source': BASE + 'stream/esData', 'indicator': row})
    return data

TERMS = ['蔬菜产量', '水果产量', '工业机器人产量', '橡胶轮胎外胎产量', '锂离子电池产量',
         '中成药产量', '原油产量', '天然气产量', '原油加工量', '精炼铜产量', '原铝产量',
         '民用钢质船舶产量', '家具制造业营业收入', '仪器仪表制造业营业收入', '通用设备制造业营业收入',
         '医药制造业营业收入', '食品制造业营业收入', '农副食品加工业营业收入', '饮料制造业营业收入',
         '白酒产量', '啤酒产量', '电梯产量', '挖掘机产量', '太阳能电池产量', '风力发电量',
         '核能发电量', '中药饮片', '集成电路产量', '电影票房', '旅游收入', '铁路机车产量',
         '医疗仪器设备及器械制造', '汽车零部件', '碳纤维', '稀土', '激光', '算力']

def main():
    candidates = {}
    def one(term):
        try:
            d = search(term)
            rows = d['data']['data']
            # Search is deliberately broad; retain results for manual metric selection.
            rows = [r for r in rows if r.get('dt') == '2024' and r.get('type_value') == '3']
            return term, rows
        except Exception as e:
            print('ERROR', term, repr(e), flush=True)
            return term, []
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for term, rows in pool.map(one, TERMS):
            candidates[term] = rows
            print(term, len(rows), [(r['show_name'], r['indic_id']) for r in rows[:12]], flush=True)
    save(DEST / 'candidates.json', candidates)

if __name__ == '__main__':
    main()
