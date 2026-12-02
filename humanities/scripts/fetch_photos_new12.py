#!/usr/bin/env python3
"""
Download 12 real, open-license (Public Domain / CC0 / CC-BY / CC-BY-SA)
wide-aspect (width > height * 1.15) 800px-wide JPEG photographs from Wikimedia Commons
for the 12 newly promoted civilization-pillar fields in catalog_72.py.

Saves JPEGs to:
  humanities/web/assets/photos/<slug>.jpg
and merges credit entries (file, title, artist, license) into:
  humanities/web/data/photo_credits.json
"""

from __future__ import annotations

import json
import re
import struct
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from catalog_72 import FIELDS_72  # noqa: E402

API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "HumanitiesAtlasBot/1.0 (https://commons.wikimedia.org; educational-atlas@example.org)"
HEADERS = {"User-Agent": USER_AGENT}
TAG_RE = re.compile(r"<[^>]+>")
DEFAULT_PROXY = "http://127.0.0.1:7897"

MIN_BYTES = 10 * 1024  # > 10 KB required
MIN_ASPECT = 1.15      # width > height * 1.15
MAX_ASPECT = 3.2

FALLBACK_QUERIES: dict[str, list[str]] = {
    "postmodern-french-theory": [
        "Bibliotheque Sainte-Genevieve reading room",
        "Bibliotheque Sainte Genevieve Paris",
        "Salle Labrouste Paris",
    ],
    "marxist-critical-philosophy": [
        "Humboldt University Berlin main building",
        "Humboldt-Universitaet Berlin Unter den Linden",
        "Humboldt University Berlin",
    ],
    "eco-philosophy-anthropocene": [
        "temperate rainforest mist",
        "Hoh Rain Forest Washington",
        "old growth rainforest fog",
    ],
    "political-economy-inequality": [
        "Palais Brongniart Paris Bourse",
        "Bourse de Paris Palais Brongniart",
        "Frankfurt Stock Exchange hall",
        "Paris School of Economics",
    ],
    "strategic-peace-studies": [
        "United Nations Security Council chamber",
        "UN Security Council New York",
        "Security Council chamber",
    ],
    "feminism-gender-theory": [
        "Passerelle Simone-de-Beauvoir Paris",
        "Passerelle Simone de Beauvoir",
        "Simone de Beauvoir bridge Paris",
    ],
    "welfare-state-social-policy": [
        "Stockholm City Hall waterfront",
        "Stockholms stadshus",
        "Stockholm City Hall Sweden",
    ],
    "postcolonial-global-south": [
        "Gedung Merdeka Bandung",
        "Gedung Merdeka Indonesia",
        "Asian African Conference Museum Bandung",
    ],
    "psychoanalysis-depth-psych": [
        "Freud Museum London",
        "Sigmund Freud Museum couch",
        "Freud Museum study",
        "Sigmund Freud Museum Vienna",
    ],
    "mythology-folklore-oral": [
        "Parthenon frieze British Museum",
        "Greek mythology marble relief",
        "Pergamon Altar relief",
    ],
    "photography-documentary": [
        "Leica M3 camera",
        "Leica rangefinder camera",
        "vintage film camera lens",
    ],
    "game-studies-interactive-art": [
        "arcade cabinets museum",
        "video game museum exhibition",
        "Computerspielemuseum Berlin",
        "retro arcade machines",
    ],
}


def clean_html(s: str) -> str:
    return re.sub(r"\s+", " ", TAG_RE.sub("", s or "")).strip()


def is_open_license(lic: str) -> bool:
    low = lic.lower()
    if any(bad in low for bad in ("non-free", "copyrighted", "fair use", "restricted", "all rights reserved", "nc", "nd")):
        # Exclude NC / ND to keep strictly PD / CC0 / CC-BY / CC-BY-SA
        return False
    allowed = (
        "public domain",
        "pd",
        "cc0",
        "cc-zero",
        "cc by",
        "cc-by",
    )
    return any(tok in low for tok in allowed)


def get_proxy() -> str:
    proxies = urllib.request.getproxies()
    return proxies.get("https") or proxies.get("http") or DEFAULT_PROXY


def build_session(proxy: str | None) -> requests.Session:
    s = requests.Session()
    s.headers.update(HEADERS)
    if proxy:
        s.proxies.update({"http": proxy, "https": proxy})
    retry = Retry(
        total=4,
        backoff_factor=1.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    return s


def curl_get(url: str, proxy: str | None, timeout: int = 30) -> bytes:
    cmd = [
        "curl.exe",
        "-sSL",
        "--fail",
        "--max-time",
        str(timeout),
        "-A",
        USER_AGENT,
    ]
    if proxy:
        cmd.extend(["-x", proxy])
    cmd.append(url)
    res = subprocess.run(cmd, capture_output=True, check=True)
    return res.stdout


def http_get_bytes(session: requests.Session, url: str, proxy: str | None, timeout: int = 30) -> bytes:
    last_err: Exception | None = None
    for attempt in range(4):
        try:
            r = session.get(url, timeout=timeout)
            if r.status_code == 429:
                wait = int(r.headers.get("Retry-After", 3 * (attempt + 1)))
                time.sleep(min(wait, 15))
                continue
            if r.status_code == 200 and r.content:
                return r.content
            last_err = RuntimeError(f"HTTP {r.status_code}")
        except Exception as e:
            last_err = e
            try:
                data = curl_get(url, proxy, timeout=timeout)
                if data:
                    return data
            except Exception as ce:
                last_err = ce
        time.sleep(1.2 * (attempt + 1))
    raise RuntimeError(f"GET failed for {url}: {last_err}")


def fetch_json(session: requests.Session, params: dict, proxy: str | None) -> dict:
    url = f"{API}?{urllib.parse.urlencode(params)}"
    raw = http_get_bytes(session, url, proxy, timeout=25)
    return json.loads(raw.decode("utf-8"))


def jpeg_dimensions(data: bytes) -> tuple[int, int] | None:
    """Parse JPEG SOF marker to get (width, height)."""
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        return None
    i = 2
    n = len(data)
    while i < n:
        if data[i] != 0xFF:
            i += 1
            continue
        while i < n and data[i] == 0xFF:
            i += 1
        if i >= n:
            break
        marker = data[i]
        i += 1
        if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
            continue
        if i + 2 > n:
            break
        seg_len = struct.unpack(">H", data[i : i + 2])[0]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            if i + 7 <= n:
                h, w = struct.unpack(">HH", data[i + 3 : i + 7])
                return (w, h)
            return None
        i += seg_len
    return None


def search_candidates(
    session: requests.Session,
    query: str,
    proxy: str | None,
    used_titles: set[str],
    limit: int = 16,
) -> list[dict]:
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrnamespace": "6",  # File: namespace
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrlimit": str(limit),
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": "800",
    }
    data = fetch_json(session, params, proxy)
    pages = list((data.get("query") or {}).get("pages", {}).values())
    if not pages:
        return []

    pages.sort(key=lambda p: p.get("index", 999))
    candidates: list[dict] = []

    for p in pages:
        title = p.get("title", "").replace("File:", "")
        if not title or title in used_titles:
            continue
        low_title = title.lower()
        if any(
            skip in low_title
            for skip in (
                "logo", "icon", "flag of", "coat of arms", "diagram", "chart", "signature",
                "execution", "bombing", "massacre", "corpse", "funeral", "plaque", "sign ",
                "map of", "plan of", "blueprint",
            )
        ):
            continue

        infos = p.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        mime = info.get("mime", "")
        if mime != "image/jpeg":
            continue

        w = info.get("width", 0)
        h = info.get("height", 0)
        if w < 600 or h < 300:
            continue
        ratio = w / max(1, h)
        if ratio <= MIN_ASPECT or ratio > MAX_ASPECT:
            continue

        meta = info.get("extmetadata") or {}
        lic = clean_html((meta.get("LicenseShortName") or {}).get("value", ""))
        if not lic or not is_open_license(lic):
            continue

        artist = clean_html((meta.get("Artist") or {}).get("value", ""))[:80]
        thumb = info.get("thumburl") or info.get("url")
        if not thumb:
            continue

        candidates.append(
            {
                "title": title,
                "thumburl": thumb,
                "url": info.get("url") or thumb,
                "license": lic,
                "artist": artist or "Wikimedia Commons",
                "width": w,
                "height": h,
            }
        )
    return candidates


def is_valid_wide_jpeg(data: bytes) -> tuple[bool, int, int]:
    if len(data) <= MIN_BYTES or data[:2] != b"\xff\xd8":
        return (False, 0, 0)
    dims = jpeg_dimensions(data)
    if not dims:
        return (False, 0, 0)
    w, h = dims
    if h <= 0 or (w / h) <= MIN_ASPECT:
        return (False, w, h)
    return (True, w, h)


def build_query_variants(slug: str, primary: str) -> list[str]:
    variants: list[str] = []
    # If primary contains " or ", put curated fallbacks first
    if " or " in primary.lower():
        variants.extend(FALLBACK_QUERIES.get(slug, []))
        for part in primary.split(" or "):
            part = part.strip()
            if part and part not in variants:
                variants.append(part)
    else:
        variants.append(primary)
        for fb in FALLBACK_QUERIES.get(slug, []):
            if fb not in variants:
                variants.append(fb)
        words = primary.split()
        if len(words) > 4:
            q4 = " ".join(words[:4])
            if q4 not in variants:
                variants.append(q4)
        if len(words) > 3:
            q3 = " ".join(words[:3])
            if q3 not in variants:
                variants.append(q3)
    return variants


def main() -> int:
    new12 = [f for f in FIELDS_72 if f.get("is_new12")]
    if len(new12) != 12:
        print(f"ERROR: Expected 12 is_new12 fields, found {len(new12)}", flush=True)
        return 1

    humanities_root = SCRIPT_DIR.parent
    photos_dir = humanities_root / "web" / "assets" / "photos"
    data_dir = humanities_root / "web" / "data"
    photos_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)
    credits_path = data_dir / "photo_credits.json"

    credits: dict[str, dict] = {}
    if credits_path.exists():
        credits = json.loads(credits_path.read_text(encoding="utf-8"))
    existing_count = len(credits)

    used_titles: set[str] = {v.get("title", "") for v in credits.values() if isinstance(v, dict)}
    proxy = get_proxy()
    session = build_session(proxy)
    print(f"Proxy: {proxy} | Existing credits: {existing_count} | Target: 12 new fields", flush=True)

    ok = 0
    misses: list[str] = []

    for idx, field in enumerate(new12, 1):
        slug = field["slug"]
        query = field["photo_query"]
        dest = photos_dir / f"{slug}.jpg"

        downloaded = False
        variants = build_query_variants(slug, query)
        for q in variants:
            try:
                candidates = search_candidates(session, q, proxy, used_titles)
            except Exception as e:
                print(f"  [!] search err for {slug} ({q}): {e}", flush=True)
                time.sleep(1.0)
                continue

            for cand in candidates:
                try:
                    data = http_get_bytes(session, cand["thumburl"], proxy, timeout=30)
                    valid, dw, dh = is_valid_wide_jpeg(data)
                    if not valid:
                        continue
                    dest.write_bytes(data)
                    credits[slug] = {
                        "file": f"./assets/photos/{slug}.jpg",
                        "title": cand["title"],
                        "artist": cand["artist"],
                        "license": cand["license"],
                    }
                    used_titles.add(cand["title"])
                    credits_path.write_text(
                        json.dumps(credits, ensure_ascii=False, indent=2),
                        encoding="utf-8",
                    )
                    ok += 1
                    downloaded = True
                    kb = len(data) // 1024
                    ratio = dw / max(1, dh)
                    print(
                        f"[{idx:02d}/12] OK   {slug:30s} | {kb:3d}KB | {dw}x{dh} ({ratio:.2f}) | {cand['license']:13s} | {cand['title'][:45]}",
                        flush=True,
                    )
                    break
                except Exception as e:
                    print(f"  [!] dl err for {slug} ({cand['title'][:30]}): {e}", flush=True)
                    time.sleep(0.5)

            if downloaded:
                break
            time.sleep(0.35)

        if not downloaded:
            misses.append(slug)
            print(f"[{idx:02d}/12] MISS {slug:30s} | query={query}", flush=True)

        time.sleep(0.4)

    credits_path.write_text(json.dumps(credits, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nFinished: {ok}/12 new photos saved to {photos_dir}", flush=True)
    print(f"photo_credits.json total entries: {len(credits)} (was {existing_count})", flush=True)
    if misses:
        print(f"Misses ({len(misses)}): {', '.join(misses)}", flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
