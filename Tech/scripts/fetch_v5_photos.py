#!/usr/bin/env python3
"""
Download 7 verified CC-licensed landscape Wikimedia Commons photos for the 7 brand-new
V5.0 domains and register their credits in web/data/photo_credits.json.
"""

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PHOTO_DIR = ROOT / "web" / "assets" / "photos"
CREDITS_PATH = ROOT / "web" / "data" / "photo_credits.json"
HEADERS = {"User-Agent": "GlobalTechAtlasV5/5.0 (https://example.com; research@example.com)"}

QUERIES = {
    "applied-math":        "Lorenz attractor phase space OR complex network visualization",
    "cloud-computing":     "server room data center racks corridor blue",
    "rf-radar":            "phased array radar dish antenna dome",
    "mining-geo":          "open pit mine haul truck massive",
    "gnss-remote-sensing": "GPS satellite orbit earth OR Sentinel satellite earth",
    "oil-gas":             "offshore oil rig platform sea sunset",
    "ceramics-glass":      "optical glass fiber laser OR technical ceramic aerospace",
}


def strip_html(s: str) -> str:
    return re.sub(r"<[^>]+>", "", s or "").strip()


def fetch_bytes(url: str, retries: int = 4) -> bytes:
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=25) as resp:
                return resp.read()
        except Exception as e:
            if attempt == retries - 1:
                raise
            wait = 3.5 * (attempt + 1)
            print(f"    backoff {wait:.1f}s ({e})")
            time.sleep(wait)
    return b""


def search_and_download(slug: str, query: str) -> dict | None:
    params = urllib.parse.urlencode({
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": f"filetype:bitmap {query}",
        "gsrnamespace": "6",
        "gsrlimit": "12",
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": "1280",
    })
    url = f"https://commons.wikimedia.org/w/api.php?{params}"
    data = json.loads(fetch_bytes(url).decode("utf-8"))
    pages = list((data.get("query") or {}).get("pages", {}).values())
    # Prefer landscape JPG/PNG with good aspect ratio (>=1.3) and CC/PD license
    candidates = []
    for p in pages:
        ii = (p.get("imageinfo") or [None])[0]
        if not ii:
            continue
        w, h = ii.get("width", 0), ii.get("height", 0)
        mime = ii.get("mime", "")
        if w < 900 or h < 450 or (w / max(h, 1)) < 1.25:
            continue
        if mime not in ("image/jpeg", "image/png"):
            continue
        meta = ii.get("extmetadata") or {}
        lic = strip_html((meta.get("LicenseShortName") or {}).get("value", ""))
        artist = strip_html((meta.get("Artist") or {}).get("value", "")) or "Wikimedia Commons"
        artist = artist.splitlines()[0][:55].strip()
        if not any(k in lic.upper() for k in ("CC", "PUBLIC DOMAIN", "PD", "GFDL")):
            continue
        thumb = ii.get("thumburl") or ii.get("url")
        score = abs((w / h) - 2.0)  # prefer wide cinematic ~2:1
        candidates.append((score, thumb, lic, artist, p.get("title", "")))

    candidates.sort(key=lambda x: x[0])
    for _, img_url, lic, artist, title in candidates[:3]:
        try:
            time.sleep(2.5)
            raw = fetch_bytes(img_url)
            if len(raw) < 15000:
                continue
            ext = ".png" if img_url.lower().endswith(".png") else ".jpg"
            out_file = PHOTO_DIR / f"{slug}{ext}"
            out_file.write_bytes(raw)
            print(f"  OK {slug:20s} <- {title[:45]} ({lic}, {len(raw)//1024}KB)")
            return {
                "file": f"./assets/photos/{slug}{ext}",
                "artist": artist,
                "license": lic,
                "source": "Wikimedia Commons",
            }
        except Exception as e:
            print(f"  RETRY {slug}: {e}")
            time.sleep(1.0)
    return None


def main():
    PHOTO_DIR.mkdir(parents=True, exist_ok=True)
    credits = json.loads(CREDITS_PATH.read_text(encoding="utf-8"))
    for slug, q in QUERIES.items():
        if slug in credits and (ROOT / "web" / credits[slug]["file"].lstrip("./")).exists():
            print(f"  SKIP {slug} (already exists)")
            continue
        meta = search_and_download(slug, q)
        if meta:
            credits[slug] = meta
        else:
            print(f"  WARN: No photo found for {slug}")
        time.sleep(0.5)
    CREDITS_PATH.write_text(json.dumps(credits, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Updated {CREDITS_PATH} (total {len(credits)} photos)")


if __name__ == "__main__":
    main()
