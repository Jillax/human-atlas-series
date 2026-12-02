# -*- coding: utf-8 -*-
"""Fetch one DuckDuckGo HTML result page and print titles plus real URLs."""
import re
import sys
import time
import urllib.parse
from pathlib import Path
import subprocess

q = sys.argv[1]
out = Path(sys.argv[2])
url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(q)
subprocess.check_call([
    "curl.exe", "-sL", "-m", "40",
    "-A", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "-H", "Accept-Language: zh-CN,zh;q=0.9",
    "-o", str(out),
    url,
])
html = out.read_text(encoding="utf-8", errors="ignore")
print("SIZE", len(html), "TITLE", re.search(r"<title>(.*?)</title>", html, re.I).group(1)[:80] if re.search(r"<title>", html) else "")
# result links
for href, text in re.findall(r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>([\s\S]*?)</a>', html):
    text = re.sub("<[^>]+>", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    m = re.search(r"uddg=([^&]+)", href)
    real = urllib.parse.unquote(m.group(1)) if m else href
    print("LINK", text[:120])
    print(" ", real[:180])
snippets = re.findall(r'class="result__snippet"[^>]*>([\s\S]*?)</(?:a|td|div)', html)
for s in snippets[:6]:
    s = re.sub("<[^>]+>", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    print("SNIP", s[:240])
