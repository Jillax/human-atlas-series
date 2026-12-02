"""Cache publicly disclosed company data for explicitly labelled representative samples.

Company revenue is never treated as provincial industry output. Registration is a
current snapshot and the fiscal period must be 2024 in every admitted annual row.
"""
import concurrent.futures
import json
import math
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent/'parts'/'codex_sources'/'listed_samples'
ROOT.mkdir(exist_ok=True)

def session():
    s=requests.Session()
    s.trust_env=False
    return s

def fetch_page(kind, page):
    path=ROOT/f'{kind}_{page:02}.json'
    if path.exists():
        return json.loads(path.read_text(encoding='utf8'))
    if kind=='annual':
        url='https://datacenter-web.eastmoney.com/api/data/v1/get'
        params={'reportName':'RPT_LICO_FN_CPD', 'columns':'ALL',
                'filter':"(REPORTDATE='2024-12-31')", 'pageSize':500,'pageNumber':page,
                'sortColumns':'SECURITY_CODE','sortTypes':'1'}
    else:
        url='https://datacenter.eastmoney.com/securities/api/data/v1/get'
        params={'reportName':'RPT_F10_ORG_BASICINFO',
                'columns':'SECUCODE,SECURITY_CODE,SECURITY_NAME_ABBR,ORG_NAME,REGIONBK,PROVINCE,REG_ADDRESS,MAIN_BUSINESS,CSRC_INDUSTRY_NAME,BOARD_NAME_1LEVEL,BOARD_NAME_2LEVEL,BOARD_NAME_3LEVEL,LISTING_DATE',
                'filter':'(SECURITY_TYPE_CODE="058001001")','pageSize':500,'pageNumber':page,
                'source':'HSF10','client':'PC','sortColumns':'SECURITY_CODE','sortTypes':'1'}
    r=session().get(url,params=params,timeout=40)
    r.raise_for_status()
    d=r.json()
    assert d.get('success'),d
    record={'source_url':r.url,'retrieved_date':'2026-11-28','data':d}
    path.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
    return record

def main():
    merged={}
    for kind in ['annual','profiles']:
        first=fetch_page(kind,1)
        pages=first['data']['result']['pages']
        print(kind,'pages',pages,'reported count',first['data']['result'].get('count'),flush=True)
        rows=list(first['data']['result']['data'])
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            for item in pool.map(lambda p:fetch_page(kind,p),range(2,pages+1)):
                rows.extend(item['data']['result']['data'])
        # Keep the latest revision, with a stable security code join.
        rows.sort(key=lambda r:(r.get('UPDATE_DATE') or '',r.get('NOTICE_DATE') or ''))
        bycode={}
        for r in rows:
            if kind=='annual' and not r['REPORTDATE'].startswith('2024-12-31'):
                raise ValueError('Wrong fiscal year')
            bycode[r['SECURITY_CODE']]=r
        merged[kind]=bycode
        print(kind,'raw rows',len(rows),'unique codes',len(bycode),flush=True)
    (ROOT/'merged.json').write_text(json.dumps(merged,ensure_ascii=False,indent=2),encoding='utf8')
    for market in ['sii','otc']:
        url=f'https://mopsov.twse.com.tw/nas/t21/{market}/t21sc03_113_12_0.html'
        try:
            r=session().get(url,timeout=30)
            (ROOT/f'taiwan_{market}_202412.html').write_bytes(r.content)
            print('Taiwan',market,r.status_code,len(r.content),flush=True)
        except Exception as exc:
            print('Taiwan error',market,str(exc)[:100],flush=True)

if __name__=='__main__':
    main()
