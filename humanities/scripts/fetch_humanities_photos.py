#!/usr/bin/env python3
"""
Download 60 real, open-license (Public Domain / CC0 / CC-BY / CC-BY-SA)
wide-aspect (width > height * 1.15) photographs from Wikimedia Commons for
《人类现代人文社科实力图谱 (1950–2026)》.

Saves 800px-wide JPEG thumbnails to:
  humanities/web/assets/photos/<slug>.jpg
and records exact author + license metadata in:
  humanities/web/data/photo_credits.json
"""

from __future__ import annotations

import json
import re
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

from catalog_60 import FIELDS_H  # noqa: E402

API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "HumanitiesAtlasBot/1.0 (https://commons.wikimedia.org; educational-atlas@example.org)"
HEADERS = {"User-Agent": USER_AGENT}
TAG_RE = re.compile(r"<[^>]+>")

MIN_BYTES = 10 * 1024  # > 10 KB required
MIN_ASPECT = 1.15      # width > height * 1.15
MAX_ASPECT = 3.2

# Curated fallback queries in case the primary query yields no wide open-license JPEG
FALLBACK_QUERIES: dict[str, list[str]] = {
    "analytic-philosophy": ["Radcliffe Camera Oxford", "Oxford Bodleian Library"],
    "continental-philosophy": ["Sorbonne Paris", "Pantheon Paris"],
    "political-philosophy": ["Widener Library Harvard", "Harvard Yard"],
    "philosophy-of-science": ["University of Vienna", "Universitaet Wien"],
    "ethics-bioethics": ["Nassau Hall Princeton", "Princeton University campus"],
    "philosophy-of-mind-ai": ["King's College Chapel Cambridge", "Cambridge University"],
    "east-asian-philosophy": ["Peking University West Gate", "Peking University Weiming Lake"],
    "global-history": ["antique world map", "Ortelius world map"],
    "modern-archaeology": ["archaeological excavation", "Pompeii ruins"],
    "economic-history": ["steam locomotive museum", "industrial revolution factory"],
    "social-microhistory": ["historic library shelves", "National Archives"],
    "intellectual-history": ["Trinity College Library Dublin", "Long Room Dublin"],
    "environmental-history": ["rice terraces", "terraced fields agriculture"],
    "history-of-science-med": ["armillary sphere", "Royal Observatory Greenwich"],
    "cultural-heritage-museology": ["British Museum Great Court", "British Museum London"],
    "macroeconomics": ["Bank of England London", "Bank of England"],
    "microeconomics-game-theory": ["chess board pieces", "chess game"],
    "institutional-dev-econ": ["container port cranes", "Port of Rotterdam"],
    "behavioral-economics": ["University of Chicago", "University of Chicago campus"],
    "modern-finance": ["New York Stock Exchange", "Wall Street New York"],
    "international-trade": ["container ship ocean", "cargo container ship"],
    "econometrics-causality": ["MIT Great Dome", "Killian Court MIT"],
    "modern-management": ["financial district skyline", "Canary Wharf skyline"],
    "social-theory": ["IG Farben Building Frankfurt", "Goethe University Frankfurt"],
    "cultural-anthropology": ["Musee du quai Branly", "Quai Branly Paris"],
    "urban-sociology": ["Shibuya crossing Tokyo", "Tokyo Shibuya"],
    "social-stratification-demo": ["residential apartment buildings", "Hong Kong apartments"],
    "economic-network-soc": ["Low Memorial Library Columbia", "Columbia University"],
    "family-gender-sociology": ["European square people", "Piazza Navona Rome"],
    "digital-sociology": ["Tokyo subway commuters", "London Underground commuters", "smartphone people city"],
    "international-relations": ["United Nations Headquarters New York", "United Nations Secretariat"],
    "comparative-politics": ["Palace of Westminster", "Houses of Parliament London"],
    "jurisprudence-rule-of-law": ["Peace Palace The Hague", "Vredespaleis"],
    "international-law": ["Palais des Nations Geneva", "Palais des Nations"],
    "law-and-economics": ["Court of Justice of the European Union", "European Court of Justice Luxembourg"],
    "public-policy-governance": ["London School of Economics", "LSE London"],
    "digital-law-ai-gov": ["European Parliament hemicycle", "European Parliament Brussels"],
    "cognitive-revolution": ["Stanford University Main Quad", "Stanford University"],
    "social-psychology": ["crowd plaza", "Grand Central Terminal crowd", "Times Square crowd"],
    "developmental-edu-psych": ["University of Geneva", "Uni Bastions Geneva"],
    "clinical-psychotherapy": ["Sigmund Freud Museum Vienna", "Freud Museum"],
    "positive-psychology": ["College Hall University of Pennsylvania", "University of Pennsylvania"],
    "neuropsychology-decision": ["fMRI brain", "MRI brain scan", "functional MRI"],
    "evolutionary-crosscultural": ["University of Michigan Law Quad", "University of Michigan"],
    "modern-linguistics": ["Rosetta Stone", "Rosetta Stone British Museum"],
    "literary-theory": ["Beinecke Library Yale", "Beinecke Rare Book Library"],
    "world-literature": ["Stockholm Concert Hall", "Konserthuset Stockholm"],
    "media-communication": ["television control room", "broadcast studio"],
    "semiotics-narratology": ["University of Bologna", "Archiginnasio Bologna"],
    "translation-studies": ["United Nations General Assembly", "simultaneous interpretation", "United Nations conference room"],
    "journalism-public-opinion": ["printing press", "newspaper printing press"],
    "digital-humanities": ["Bibliotheque nationale de France", "BnF Paris"],
    "contemporary-art-history": ["Tate Modern Turbine Hall", "Tate Modern London"],
    "contemporary-architecture": ["Guggenheim Museum Bilbao", "Guggenheim Bilbao"],
    "urban-planning-landscape": ["Eixample Barcelona aerial", "Barcelona Eixample"],
    "film-theory-cinema": ["film projector", "35mm projector cinema", "movie theater cinema"],
    "musicology-sound": ["Elbphilharmonie Hamburg", "Elbphilharmonie concert hall"],
    "industrial-ux-design": ["Bauhaus Dessau", "Bauhaus building Dessau"],
    "comparative-religion-myth": ["Hagia Sophia interior", "Hagia Sophia dome"],
    "cultural-studies-pop": ["Centre Pompidou Paris", "Centre Pompidou"],
}


def clean_html(s: str) -> str:
    return re.sub(r"\s+", " ", TAG_RE.sub("", s or "")).strip()


def is_open_license(lic: str) -> bool:
    low = lic.lower()
    if any(bad in low for bad in ("non-free", "copyrighted", "fair use", "restricted", "all rights reserved")):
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


def get_system_proxy() -> str | None:
    proxies = urllib.request.getproxies()
    return proxies.get("https") or proxies.get("http")


def build_session() -> requests.Session:
    s = requests.Session()
    s.headers.update(HEADERS)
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
            # Fallback to curl.exe on SSL/connection issues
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
        # Skip obvious diagrams/maps/icons/logos/portraits or inappropriate historical violence
        low_title = title.lower()
        if any(
            skip in low_title
            for skip in (
                "logo", "icon", "flag of", "coat of arms", "diagram", "chart", "signature",
                "execution", "bombing", "massacre", "corpse", "funeral", "asleep in a punter",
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


def is_valid_jpeg(data: bytes) -> bool:
    return len(data) > MIN_BYTES and data[:2] == b"\xff\xd8"


def build_query_variants(slug: str, primary: str) -> list[str]:
    override_first = {
        "political-philosophy": ["Widener Library Harvard Yard", "Harvard Widener Library"],
        "family-gender-sociology": ["Piazza Navona Rome", "Grand Place Brussels people"],
        "urban-planning-landscape": ["Eixample Barcelona aerial view", "Central Park New York aerial"],
    }
    variants = list(override_first.get(slug, [])) + [primary]
    words = primary.split()
    if len(words) > 4:
        variants.append(" ".join(words[:4]))
    if len(words) > 3:
        variants.append(" ".join(words[:3]))
    for fb in FALLBACK_QUERIES.get(slug, []):
        if fb not in variants:
            variants.append(fb)
    if len(words) > 2:
        short2 = " ".join(words[:2])
        if short2 not in variants:
            variants.append(short2)
    return variants


def main() -> int:
    humanities_root = SCRIPT_DIR.parent
    photos_dir = humanities_root / "web" / "assets" / "photos"
    data_dir = humanities_root / "web" / "data"
    photos_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)
    credits_path = data_dir / "photo_credits.json"

    credits: dict[str, dict] = {}
    if credits_path.exists():
        try:
            credits = json.loads(credits_path.read_text(encoding="utf-8"))
        except Exception:
            credits = {}

    used_titles: set[str] = {v.get("title", "") for v in credits.values() if isinstance(v, dict)}
    proxy = get_system_proxy()
    session = build_session()
    print(f"Proxy detected: {proxy or 'none'}", flush=True)

    ok = 0
    misses: list[str] = []

    for idx, field in enumerate(FIELDS_H, 1):
        slug = field["slug"]
        query = field["photo_query"]
        dest = photos_dir / f"{slug}.jpg"

        if dest.exists() and dest.stat().st_size > MIN_BYTES and slug in credits:
            ok += 1
            print(f"[{idx:02d}/60] SKIP {slug:28s} (already valid: {dest.stat().st_size // 1024} KB)", flush=True)
            continue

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
                    if not is_valid_jpeg(data):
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
                    ratio = cand["width"] / max(1, cand["height"])
                    print(
                        f"[{idx:02d}/60] OK   {slug:28s} | {kb:3d}KB | {ratio:.2f} | {cand['license']:12s} | {cand['title'][:42]}",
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
            print(f"[{idx:02d}/60] MISS {slug:28s} | query={query}", flush=True)

        time.sleep(0.4)

    credits_path.write_text(json.dumps(credits, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nFinished: {ok}/{len(FIELDS_H)} photos saved to {photos_dir}", flush=True)
    if misses:
        print(f"Misses ({len(misses)}): {', '.join(misses)}", flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
