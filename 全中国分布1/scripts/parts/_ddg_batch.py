# -*- coding: utf-8 -*-
"""Print top DuckDuckGo links for several official-data queries."""
import re
import time
import urllib.parse
import urllib.request

QUERIES = [
    "2024年各省蔬菜产量 万吨",
    "2024年各省水产品产量 渔业",
    "2024年分省原油产量 万吨",
    "2024年分省核电发电量",
    "2024年造船完工量 分地区 船舶工业协会",
    "2024年各省白酒产量 万千升",
    "2024年各省旅游收入 文旅部",
    "2024年分省工业机器人产量",
]

def search(q):
    url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(q)
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept-Language": "zh-CN,zh;q=0.9",
    })
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    print("\n==", q, "bytes", len(html))
    if "result__a" not in html:
        print("  no results")
        return
    for href, text in re.findall(r'class="result__a"[^>]*href="([^"]+)"[^>]*>([\s\S]*?)</a>', html)[:5]:
        text = re.sub("<[^>]+>", "", text)
        text = re.sub(r"\s+", " ", text).strip()
        m = re.search(r"uddg=([^&]+)", href)
        real = urllib.parse.unquote(m.group(1)) if m else href
        print(" ", text[:90])
        print("   ", real[:160])

for i, q in enumerate(QUERIES):
    if i:
        time.sleep(2)
    try:
        search(q)
    except Exception as e:
        print("ERR", q, e)
