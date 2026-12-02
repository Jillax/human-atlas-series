#!/usr/bin/env python3
"""Download House Administration CMO lists for the 107th–119th Congresses."""

from __future__ import annotations

import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "cmo"
INDEX_URL = "https://cha.house.gov/congressional-member-and-staff-organizations"
UA = {"User-Agent": "congress-caucus-radar/0.1 (research; local scoring)"}


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as resp:
        return resp.read()


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    html = fetch(INDEX_URL).decode("utf-8", "replace")
    (RAW / "_index.html").write_text(html, encoding="utf-8")
    lists = re.findall(r'<ul class="chaList">(.*?)</ul>', html, flags=re.S)
    if not lists:
        raise SystemExit("No chaList found on the House Administration page")
    pairs = re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>', lists[0], flags=re.S)
    manifest = []
    for href, label_html in pairs:
        label = re.sub(r"<[^>]+>", "", label_html)
        label = re.sub(r"\s+", " ", label).strip()
        match = re.search(r"(\d+)(?:st|nd|rd|th) Congress CMO", label)
        if not match:
            continue
        congress = int(match.group(1))
        url = href if href.startswith("http") else "https:" + href
        dest = RAW / f"cmo_{congress}.pdf"
        if not dest.exists() or dest.stat().st_size < 1000:
            data = fetch(url)
            dest.write_bytes(data)
        manifest.append(f"{congress}\t{dest.stat().st_size}\t{url}")
        print(f"{congress} {dest.stat().st_size} {url}")
    (RAW / "manifest.tsv").write_text("\n".join(manifest) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
