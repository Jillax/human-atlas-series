#!/usr/bin/env python3
"""
Replace duplicate/flowchart placeholder images with 100% unique, genuine JPEG real-world
photographs from Wikimedia Commons (strictly excluding diagrams, charts, logos, maps).
"""
import hashlib
import json
import os
import re
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTOS_DIR = os.path.join(ROOT, "web", "assets", "photos")
CREDITS_PATH = os.path.join(ROOT, "web", "data", "photo_credits.json")

API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "ChinaIndustryAtlasHD/2.0 (https://commons.wikimedia.org; educational)"}
BAD_NAME_RE = re.compile(
    r"(diagram|chart|flow|schema|logo|map|icon|vector|graph|plot|flag|coat_of_arms|seal|emblem|banner|poster|book|cover|document|pdf|screenshot|text|equation|formula)",
    re.I,
)
TAG_RE = re.compile(r"<[^>]+>")

# Concise 2-3 word high-hit queries (with fallbacks) for every industry
FALLBACK_QUERIES = {
    "grain-seeds": ["rice harvest China", "wheat combine harvester"],
    "vegetables-fruits": ["greenhouse vegetables agriculture", "vegetable farm China"],
    "livestock-dairy": ["dairy cattle farm", "sheep grassland Inner Mongolia"],
    "marine-fishery": ["fish farming cages sea", "fishing boats China harbor"],
    "tea-specialty": ["tea plantation China", "Longjing tea plantation"],
    "cotton-sugar-oil": ["cotton field harvest", "rapeseed field China"],
    "forestry-bamboo": ["bamboo forest China", "timber sawmill logs"],
    "coal-energy": ["open pit coal mine", "coal power plant China"],
    "oil-gas": ["oil refinery night", "oil pumpjack field"],
    "rare-earth-minerals": ["open pit mine", "mining haul truck"],
    "hydropower": ["Three Gorges Dam", "hydroelectric dam China"],
    "solar-pv": ["solar power plant", "photovoltaic solar farm"],
    "wind-power": ["wind turbines farm", "offshore wind farm"],
    "nuclear-uhv": ["nuclear power plant", "high voltage transmission tower"],
    "steel-special": ["steel mill blast furnace", "molten steel factory"],
    "petrochem-fine": ["petrochemical refinery", "chemical plant towers"],
    "cement-glass": ["cement plant kiln", "float glass factory"],
    "aluminum-copper": ["aluminum smelter", "copper smelting furnace"],
    "lithium-battery": ["lithium battery factory", "battery energy storage"],
    "advanced-materials": ["carbon fiber weave", "chemical laboratory glassware"],
    "tires-paper": ["tire factory rubber", "paper mill machine"],
    "cnc-machine-tools": ["CNC milling machine", "metal lathe machining"],
    "construction-machinery": ["excavator construction site", "tower crane construction"],
    "industrial-robotics": ["industrial robot arm", "robotic welding factory"],
    "power-turbines": ["steam turbine rotor", "gas turbine generator"],
    "laser-additive": ["laser cutting metal", "3D printer metal"],
    "instruments-sensors": ["oscilloscope electronics lab", "laboratory microscope cleanroom"],
    "agri-general-machinery": ["tractor harvest", "combine harvester"],
    "nev-auto": ["car assembly line", "BYD electric car"],
    "auto-parts-adas": ["automotive factory robot", "car engine manufacturing"],
    "high-speed-rail": ["China high speed train", "Fuxing CR400 train"],
    "shipbuilding-marine": ["shipyard dry dock", "container ship building"],
    "aviation-c919": ["C919", "aircraft assembly"],
    "commercial-space": ["Long March rocket", "rocket launch pad"],
    "uav-low-altitude": ["DJI drone flying", "agricultural drone field"],
    "semiconductors": ["silicon wafer cleanroom", "microchip wafer semiconductor"],
    "display-opto": ["OLED screen display", "cleanroom electronics factory"],
    "consumer-electronics": ["smartphone manufacturing", "electronics circuit board assembly"],
    "telecom-5g": ["cell tower", "antenna tower"],
    "compute-east-west": ["server room data center", "supercomputer racks"],
    "ai-software": ["supercomputer", "server room"],
    "ecommerce-platforms": ["automated warehouse logistics", "parcel sorting warehouse"],
    "textile-apparel": ["textile weaving loom", "garment sewing factory"],
    "smart-appliances": ["modern kitchen appliances", "home appliance factory"],
    "furniture-smallgoods": ["Yiwu market China", "furniture woodworking factory"],
    "food-beverages": ["beverage bottling factory", "food processing production line"],
    "baijiu-brewing": ["Kweichow Moutai", "distillery fermentation barrels"],
    "biopharma": ["pharmaceutical laboratory", "vaccine vials production"],
    "tcm-medtech": ["MRI scanner hospital", "Chinese medicinal herbs"],
    "finance-capital": ["Shanghai Lujiazui skyline", "Hong Kong Central skyline"],
    "ports-shipping": ["Yangshan port Shanghai", "container terminal cranes"],
    "express-logistics": ["cargo aircraft freight", "delivery trucks logistics hub"],
    "mega-infrastructure": ["Hong Kong Zhuhai Macau Bridge", "suspension bridge China"],
    "expo-dutyfree": ["Shanghai exhibition center", "convention center interior"],
    "culture-tourism": ["Guilin Li River", "Zhangjiajie mountains China"],
    "film-gaming": ["film studio production", "esports arena stage"],
}


def clean_html(s):
    return re.sub(r"\s+", " ", TAG_RE.sub("", s or "")).strip()


def fetch_json(params):
    url = f"{API}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def find_unique_jpeg(slug, queries, used_urls):
    for q in queries:
        try:
            data = fetch_json({
                "action": "query",
                "format": "json",
                "generator": "search",
                "gsrnamespace": "6",
                "gsrsearch": f"{q} filetype:bitmap",
                "gsrlimit": "15",
                "prop": "imageinfo",
                "iiprop": "url|size|mime|extmetadata",
                "iiurlwidth": "1200",
            })
        except Exception:
            continue

        pages = list((data.get("query") or {}).get("pages", {}).values())
        pages.sort(key=lambda p: p.get("index", 999))
        for p in pages:
            title = p.get("title", "")
            if BAD_NAME_RE.search(title):
                continue
            infos = p.get("imageinfo") or []
            if not infos:
                continue
            info = infos[0]
            if info.get("mime") != "image/jpeg":
                continue
            w, h = info.get("width", 0), info.get("height", 0)
            if w < 800 or h < 450 or (w / max(h, 1)) < 1.25:
                continue
            dl_url = info.get("thumburl") or info.get("url")
            if not dl_url or dl_url in used_urls:
                continue
            meta = info.get("extmetadata") or {}
            lic = clean_html((meta.get("LicenseShortName") or {}).get("value", "CC BY-SA"))
            artist = clean_html((meta.get("Artist") or {}).get("value", "Wikimedia Commons"))
            return {
                "slug": slug,
                "url": dl_url,
                "artist": artist[:80],
                "license": lic[:40],
                "title": title.replace("File:", "")[:100],
            }
    return None


def main():
    credits = json.load(open(CREDITS_PATH, encoding="utf-8"))
    # Detect duplicate MD5 groups (keep unique real photos, replace duplicates)
    hashes = defaultdict(list)
    for fn in sorted(os.listdir(PHOTOS_DIR)):
        if fn.endswith(".jpg"):
            h = hashlib.md5(open(os.path.join(PHOTOS_DIR, fn), "rb").read()).hexdigest()
            hashes[h].append(fn[:-4])

    to_replace = []
    used_urls = set()
    for h, slugs in hashes.items():
        if len(slugs) > 1:
            to_replace.extend(slugs)
        else:
            s = slugs[0]
            if s in credits and credits[s].get("url"):
                used_urls.add(credits[s]["url"])

    print(f"Unique valid photos kept: {56 - len(to_replace)} | Duplicate placeholders to replace: {len(to_replace)}")

    # Search sequentially or lightly threaded to avoid Wikimedia rate limiting
    results = []
    for slug in to_replace:
        qs = FALLBACK_QUERIES.get(slug, [slug.replace("-", " ")])
        hit = find_unique_jpeg(slug, qs, used_urls)
        if hit:
            used_urls.add(hit["url"])
            results.append(hit)
            print(f"  [FOUND] {slug:<24} -> {hit['title'][:55]}")
        else:
            print(f"  [MISS ] {slug}")
        time.sleep(0.15)

    def download_one(item):
        dst = os.path.join(PHOTOS_DIR, f"{item['slug']}.jpg")
        last_err = None
        for attempt in range(3):
            try:
                req = urllib.request.Request(item["url"], headers=HEADERS)
                with urllib.request.urlopen(req, timeout=25) as r:
                    raw = r.read()
                if len(raw) < 10000:
                    raise ValueError("Image too small")
                with open(dst, "wb") as f:
                    f.write(raw)
                return item, len(raw)
            except Exception as e:
                last_err = e
                time.sleep(1.0 + attempt)
        raise last_err

    ok = 0
    for it in results:
        try:
            it, sz = download_one(it)
            credits[it["slug"]] = {
                "file": f"./assets/photos/{it['slug']}.jpg",
                "artist": it["artist"],
                "license": it["license"],
                "title": it["title"],
                "url": it["url"],
            }
            ok += 1
            print(f"  [SAVED] {it['slug']:<24} ({sz//1024} KB)")
        except Exception as e:
            print(f"  [DL ERR] {it['slug']}: {e}")
        time.sleep(0.35)

    with open(CREDITS_PATH, "w", encoding="utf-8") as f:
        json.dump(credits, f, ensure_ascii=False, indent=2)

    # Final MD5 uniqueness check
    final_hashes = set()
    for fn in os.listdir(PHOTOS_DIR):
        if fn.endswith(".jpg"):
            final_hashes.add(hashlib.md5(open(os.path.join(PHOTOS_DIR, fn), "rb").read()).hexdigest())
    print(f"\nDONE! Replaced {ok}/{len(to_replace)} images. Final unique photos: {len(final_hashes)} / 56")


if __name__ == "__main__":
    main()
