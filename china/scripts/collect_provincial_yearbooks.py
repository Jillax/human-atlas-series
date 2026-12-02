"""Collect official yearbook entrances and preserve HTML for source discovery."""
import concurrent.futures
import json
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent / 'parts' / 'codex_sources' / 'provincial_yearbooks'
ROOT.mkdir(exist_ok=True)

def session():
    s = requests.Session()
    s.trust_env = False
    return s

def decode(response):
    for encoding in ['utf-8', 'gb18030']:
        try:
            return response.content.decode(encoding)
        except UnicodeError:
            pass
    return response.text

def entrances():
    r = session().get('https://lecondata.com/statistic_web.html', timeout=20)
    soup = BeautifulSoup(r.content, 'html.parser')
    result = []
    for a in soup.find_all('a'):
        label, href = a.get_text(strip=True), a.get('href', '')
        if '统计年鉴' in label and '中国统计年鉴' not in label and ('gov.cn' in href or 'nxdata.com.cn' in href):
            result.append({'province': label.replace('统计年鉴', ''), 'url': href})
    return result

def collect(item):
    result = dict(item)
    try:
        r = session().get(item['url'], timeout=15)
        html = decode(r)
        (ROOT/(item['province']+'_entrance.html')).write_text(html, encoding='utf8')
        soup = BeautifulSoup(html, 'html.parser')
        found = []
        for a in soup.find_all('a'):
            title, href = a.get_text(' ', strip=True), a.get('href', '')
            if href and ('2025' in title or '2025' in href or ('年鉴' in title and '2024' in title)):
                found.append({'title': title, 'url': urljoin(r.url, href)})
        frames = [urljoin(r.url, x['src']) for x in soup.find_all(['frame','iframe']) if x.get('src')]
        result.update(status=r.status_code, final_url=r.url, candidates=found, frames=frames)
    except Exception as exc:
        result['error'] = str(exc)[:180]
    print(item['province'], result.get('status', result.get('error')), result.get('candidates', [])[:3], flush=True)
    return result

def main():
    items = entrances()
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(collect, items))
    (ROOT/'entrances.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf8')

def collect_directories():
    items = json.loads((ROOT/'entrances.json').read_text(encoding='utf8'))
    starts = {}
    for item in items:
        choices = [c for c in item.get('candidates', []) if '2025' in c['title'] and '年鉴' in c['title'] and c['url'].startswith('http')]
        if choices:
            starts[item['province']] = choices[0]['url']
    starts.update({'北京':'https://nj.tjj.beijing.gov.cn/nj/main/2025-tjnj/zk/e/indexch.htm',
                   '辽宁':'https://tjj.ln.gov.cn/tjj/tjsj/otherpages/2025/indexch.htm',
                   '贵州':'https://hgk.guizhou.gov.cn/publish/tj/2025/zk/indexch.htm',
                   '广西':'https://tjj.gxzf.gov.cn/tjsj/tjnj/material/tjnj20200415/2025/indexch.htm'})
    def one(pair):
        province, start = pair
        queue, seen, links = [(start, 0)], set(), []
        while queue:
            url, depth = queue.pop(0)
            if url in seen or depth > 3:
                continue
            seen.add(url)
            try:
                r = session().get(url, timeout=15)
                html = decode(r)
                (ROOT/(province+'_directory_'+str(len(seen))+'.html')).write_text(html, encoding='utf8')
                soup = BeautifulSoup(html, 'html.parser')
                for a in soup.find_all('a'):
                    title, href = a.get_text(' ', strip=True), a.get('href','')
                    if href and '工业' in title:
                        links.append({'title': title, 'url': urljoin(r.url, href)})
                for frame in soup.find_all(['frame','iframe']):
                    src = frame.get('src','')
                    if src and ('left' in src.lower() or 'index' in src.lower() or frame.get('name')=='contents') and not any(s in src for s in ['head','bottom']):
                        queue.append((urljoin(r.url,src), depth+1))
            except Exception as exc:
                print('DIRECTORY ERROR', province, str(exc)[:100], flush=True)
        print('DIRECTORY', province, [(x['title'],x['url']) for x in links], flush=True)
        return province, {'start':start,'visited':list(seen),'industrial_tables':links}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        result = dict(pool.map(one,starts.items()))
    (ROOT/'industrial_directories.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')

if __name__ == '__main__':
    import sys
    collect_directories() if '--directories' in sys.argv else main()
