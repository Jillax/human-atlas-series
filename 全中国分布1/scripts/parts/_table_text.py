# -*- coding: utf-8 -*-
import re
import sys
from pathlib import Path

html = Path(sys.argv[1]).read_text(encoding="utf-8", errors="ignore")
# keep table-ish region
html = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
html = re.sub(r"<br\s*/?>", "\n", html, flags=re.I)
html = re.sub(r"</tr>", "\n", html, flags=re.I)
html = re.sub(r"</t[dh]>", "\t", html, flags=re.I)
html = re.sub(r"</p>", "\n", html, flags=re.I)
text = re.sub(r"<[^>]+>", "", html)
text = re.sub(r"&nbsp;", " ", text)
text = re.sub(r"[ \t]+\n", "\n", text)
text = re.sub(r"\n{3,}", "\n\n", text)
Path(sys.argv[2]).write_text(text, encoding="utf-8")
print("chars", len(text))
