# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\03_工作项目\做视频\全中国分布1\scripts\parts\_yb_left.htm").read_bytes().decode("gb18030", "replace")
links = re.findall(r"href='([^']+)'[^>]*>([\s\S]*?)</a>", html)
for href, t in links:
    t = re.sub("<[^>]+>", "", t)
    t = re.sub(r"\s+", "", t)
    if href.startswith("html/C16-") or href.startswith("html/C08-2") or href.startswith("html/C12-"):
        print(f"{t}\t{href}")
