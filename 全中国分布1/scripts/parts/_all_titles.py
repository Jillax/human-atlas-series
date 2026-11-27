# -*- coding: utf-8 -*-
import json
import re
import sys
from pathlib import Path

raw = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
html = raw.get("data", {}).get("html", "")
pairs = re.findall(r'href="([^"]+)"[^>]*title="([^"]+)"', html)
print("items", len(pairs))
for href, title in pairs:
    print(title[:100])
    print(" ", href[:180])
