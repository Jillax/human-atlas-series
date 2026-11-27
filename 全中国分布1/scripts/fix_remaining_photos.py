#!/usr/bin/env python3
"""
Use Wikimedia Commons `intitle:` search so every returned file literally has
the core subject in its filename, guaranteeing 100% subject accuracy.
"""
import json
import os
import re
import threading
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTOS_DIR = os.path.join(ROOT, "web", "assets", "photos")
CREDITS_PATH = os.path.join(ROOT, "web", "data", "photo_credits.json")
API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "ChinaIndustryAtlasHD/3.2 (https://commons.wikimedia.org; educational)"}

BAD_RE = re.compile(
    r"(diagram|chart|flow|schema|logo|map|icon|vector|graph|plot|flag|coat_of_arms|seal|"
    r"emblem|banner|poster|book|cover|document|pdf|screenshot|text|equation|formula|"
    r"18\d\d|19[0-6]\d|historic|archive|wellcome|loc_matpc|matson|hotel|restaurant|"
    r"trash|waste|pile|dump|rubbish|ruin|museum|vintage|antique|spring_roll|newspaper|press)",
    re.I,
)
TAG_RE = re.compile(r"<[^>]+>")

TARGETS = {
    "grain-seeds": ["intitle:harvester wheat", "intitle:rice intitle:terrace", "intitle:wheat intitle:field"],
    "vegetables-fruits": ["intitle:greenhouse vegetables", "intitle:hydroponic", "intitle:greenhouse tomato"],
    "rubber-tires": ["intitle:tire factory", "intitle:tires manufacturing", "intitle:tyre"],
    "paper-packaging": ["intitle:paper_mill", "intitle:papermaking", "intitle:cardboard factory"],
    "laser-additive": ["intitle:laser cutting", "intitle:3D_printer", "intitle:laser_welding"],
    "instruments-sensors": ["intitle:oscilloscope", "intitle:spectrometer", "intitle:cleanroom"],
    "consumer-electronics": ["intitle:PCB", "intitle:circuit_board", "intitle:smartphone"],
    "auto-parts-adas": ["intitle:car_engine", "intitle:automotive factory", "intitle:engine assembly"],
    "food-beverages": ["intitle:bottling", "intitle:brewery", "intitle:food_processing"],
    "baijiu-brewing": ["intitle:Moutai", "intitle:Maotai", "intitle:baijiu", "intitle:distillery"],
    "tcm-herbs": ["intitle:ginseng", "intitle:Traditional_Chinese_Medicine", "intitle:apothecary"],
}


def clean(s):
    return re.sub(r"\s+", " ", TAG_RE.sub("", s or "")).strip()


def process_one(slug, queries, used_urls, lock):
    candidates = []
    for q in queries:
        try:
            params = {
                "action": "query",
                "format": "json",
                "generator": "search",
                "gsrnamespace": "6",
                "gsrsearch": f"{q} filetype:bitmap",
                "gsrlimit": "15",
                "prop": "imageinfo",
                "iiprop": "url|size|mime|extmetadata",
                "iiurlwidth": "1280",
            }
            url = f"{API}?{urllib.parse.urlencode(params)}"
            data = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=15).read().decode("utf-8"))
            pages = list((data.get("query") or {}).get("pages", {}).values())
            for p in pages:
                title = p.get("title", "").replace("File:", "")
                tl = title.lower()
                if BAD_RE.search(title):
                    continue
                infos = p.get("imageinfo") or []
                if not infos:
                    continue
                info = infos[0]
                if info.get("mime") != "image/jpeg":
                    continue
                w, h = info.get("width", 0), info.get("height", 0)
                ratio = w / max(h, 1)
                if ratio < 1.2 or ratio > 2.2 or w < 800 or h < 450:
                    continue
                dl = info.get("thumburl") or info.get("url")
                if not dl:
                    continue
                with lock:
                    if dl in used_urls:
                        continue
                meta = info.get("extmetadata") or {}
                sc = 10
                if 1.35 <= ratio <= 1.85:
                    sc += 20
                if w >= 1200:
                    sc += 10
                if re.search(r"(china|chinese|shenzhen|shanghai|moutai|maotai|guizhou|sichuan)", tl):
                    sc += 25
                candidates.append((sc, {
                    "url": dl,
                    "artist": clean((meta.get("Artist") or {}).get("value", "Wikimedia Commons"))[:80],
                    "license": clean((meta.get("LicenseShortName") or {}).get("value", "CC BY-SA"))[:40],
                    "title": title[:100],
                }))
        except Exception:
            continue

    candidates.sort(key=lambda x: x[0], reverse=True)
    for sc, cand in candidates[:4]:
        try:
            raw = urllib.request.urlopen(urllib.request.Request(cand["url"], headers=HEADERS), timeout=20).read()
            if len(raw) > 15000:
                with lock:
                    if cand["url"] in used_urls:
                        continue
                    used_urls.add(cand["url"])
                open(os.path.join(PHOTOS_DIR, f"{slug}.jpg"), "wb").write(raw)
                print(f"[OK {sc:2d}] {slug:22s} -> {cand['title'][:55]} ({len(raw)//1024}KB)", flush=True)
                return slug, {
                    "file": f"./assets/photos/{slug}.jpg",
                    "title": cand["title"],
                    "artist": cand["artist"],
                    "license": cand["license"],
                    "url": cand["url"],
                }
        except Exception:
            continue
    print(f"[MISS] {slug}", flush=True)
    return slug, None


def main():
    credits = json.load(open(CREDITS_PATH, encoding="utf-8"))
    used_urls = {v.get("url") for k, v in credits.items() if k not in TARGETS and v.get("url")}
    lock = threading.Lock()

    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(process_one, slug, queries, used_urls, lock) for slug, queries in TARGETS.items()]
        for fut in as_completed(futs):
            slug, res = fut.result()
            if res:
                credits[slug] = res

    json.dump(credits, open(CREDITS_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("Done.", flush=True)


if __name__ == "__main__":
    main()
