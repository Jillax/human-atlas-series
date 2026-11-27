# -*- coding: utf-8 -*-
import urllib.parse
import urllib.request
from pathlib import Path

base = "https://www.miit.gov.cn/rjnj2024/rj/"
name = "第二章/2-1 2024年各省市软件和信息技术服务业主要业务指标汇总表（一）.html"
url = base + urllib.parse.quote(name)
out = Path(r"D:\03_工作项目\做视频\全中国分布1\scripts\parts\_soft_t21.html")
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=40) as resp:
    data = resp.read()
out.write_bytes(data)
print("bytes", len(data), "url", url)
