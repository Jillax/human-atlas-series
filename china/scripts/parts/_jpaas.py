# -*- coding: utf-8 -*-
"""Fetch one MIIT column listing and print article titles."""
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

page_id = sys.argv[1]
out = Path(sys.argv[2])
q = urllib.parse.urlencode({
    "parseType": "buildstatic",
    "webId": "8d828e408d90447786ddbe128d495e9e",
    "tplSetId": "209741b2109044b5b7695700b2bec37e",
    "pageType": "column",
    "tagId": "右侧内容",
    "pageId": page_id,
})
url = "https://www.miit.gov.cn/api-gateway/jpaas-publish-server/front/page/build/unit?" + q
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=40) as resp:
    raw = resp.read()
out.write_bytes(raw)
data = json.loads(raw.decode("utf-8", "replace"))
html = data.get("data", {}).get("html", "")
pairs = re.findall(r'href="([^"]+)"[^>]*title="([^"]+)"', html)
print("items", len(pairs))
for href, title in pairs:
    if any(k in title for k in ("2024", "2025年")):
        print(title[:90])
        print(" ", href[:160])
