# -*- coding: utf-8 -*-
import json
import re
import sys
from pathlib import Path

raw = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
html = raw["data"]["html"]
pairs = re.findall(r'href="([^"]+)"[^>]*title="([^"]+)"', html)
print("items", len(pairs))
for href, title in pairs:
    if any(k in title for k in ("2024", "2025年我国", "2025年1月", "2025年全年")):
        print(title)
        print(" ", href)
