#!/usr/bin/env python3
"""Replace the 640x480 sociolinguistics banner with a wide Commons JPEG >= 1200px."""

from __future__ import annotations

import json
from pathlib import Path

import fetch_humanities_photos as ph

SLUG = "sociolinguistics-pragmatics"
QUERIES = [
    "conversation linguistics seminar",
    "university lecture hall wide",
    "Bodleian Library interior",
    "library reading room wide",
    "Oxford Bodleian Library",
]


def search_wide(session, query, proxy):
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrnamespace": "6",
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrlimit": "20",
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": "1600",
    }
    data = ph.fetch_json(session, params, proxy)
    pages = list((data.get("query") or {}).get("pages", {}).values())
    pages.sort(key=lambda p: p.get("index", 999))
    found = []
    for p in pages:
        title = p.get("title", "").replace("File:", "")
        low = title.lower()
        if any(s in low for s in ("logo", "icon", "flag of", "diagram", "chart", "portrait", "map of")):
            continue
        infos = p.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        if info.get("mime") != "image/jpeg":
            continue
        w, h = info.get("width", 0), info.get("height", 0)
        if w < 1200 or w <= h:
            continue
        ratio = w / max(1, h)
        if ratio <= 1.15 or ratio > 3.2:
            continue
        meta = info.get("extmetadata") or {}
        lic = ph.clean_html((meta.get("LicenseShortName") or {}).get("value", ""))
        if not lic or not ph.is_open_license(lic):
            continue
        artist = ph.clean_html((meta.get("Artist") or {}).get("value", ""))[:80] or "Wikimedia Commons"
        url = info.get("thumburl") or info.get("url")
        if not url:
            continue
        found.append({"title": title, "url": url, "license": lic, "artist": artist, "width": w, "height": h})
    return found


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    dest = root / "web" / "assets" / "photos" / f"{SLUG}.jpg"
    credits_path = root / "web" / "data" / "photo_credits.json"
    credits = json.loads(credits_path.read_text(encoding="utf-8"))
    proxy = ph.get_system_proxy()
    session = ph.build_session()
    for q in QUERIES:
        try:
            cands = search_wide(session, q, proxy)
        except Exception as exc:
            print("search fail", q, exc)
            continue
        for cand in cands:
            try:
                data = ph.http_get_bytes(session, cand["url"], proxy, timeout=40)
            except Exception as exc:
                print("dl fail", cand["title"], exc)
                continue
            if not ph.is_valid_jpeg(data):
                continue
            dest.write_bytes(data)
            credits[SLUG] = {
                "file": f"./assets/photos/{SLUG}.jpg",
                "title": cand["title"],
                "artist": cand["artist"],
                "license": cand["license"],
            }
            credits_path.write_text(json.dumps(credits, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"OK {cand['width']}x{cand['height']} {cand['license']} {cand['title']}")
            return
    raise SystemExit("no wide image found")


if __name__ == "__main__":
    main()
