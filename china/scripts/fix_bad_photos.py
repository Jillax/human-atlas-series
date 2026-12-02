#!/usr/bin/env python3
"""
Smart Wikimedia Commons photo fetcher with strict relevance, aspect-ratio,
and anti-historical/anti-offtopic filtering.
"""
import json
import os
import re
import threading
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTOS_DIR = os.path.join(ROOT, "web", "assets", "photos")
CREDITS_PATH = os.path.join(ROOT, "web", "data", "photo_credits.json")
API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "ChinaIndustryAtlasHD/3.0 (https://commons.wikimedia.org; educational)"}

BAD_RE = re.compile(
    r"(diagram|chart|flow|schema|logo|map|icon|vector|graph|plot|flag|coat_of_arms|seal|"
    r"emblem|banner|poster|book|cover|document|pdf|screenshot|text|equation|formula|"
    r"skeleton|skull|bone|grave|tomb|burial|archaeolog|excavation|ruin|anyang|"
    r"18\d\d|19[0-5]\d|historic|archive|wellcome|loc_matpc|matson|"
    r"inaugurat|minister|president|ceremony|trash|waste|pile|dump|rubbish|"
    r"c-17|globemaster|air_force|military|epstein|efta)",
    re.I,
)
TAG_RE = re.compile(r"<[^>]+>")

TARGETS = {
    "grain-seeds": ["combine harvester wheat field", "rice terrace harvest China", "golden wheat field harvest"],
    "vegetables-fruits": ["greenhouse agriculture vegetables", "hydroponic greenhouse farm"],
    "livestock-dairy": ["modern dairy farm cows", "cattle pasture grassland"],
    "marine-fishery": ["aquaculture fish farm sea cages", "fishing harbor boats China"],
    "tea-specialty": ["Longjing tea plantation Hangzhou", "tea plantation terraces China"],
    "forestry-bamboo": ["bamboo forest China", "Anji bamboo forest"],
    "coal-energy": ["open pit coal mine", "coal mine excavator", "coal fired power plant"],
    "wind-power": ["wind farm turbines mountains", "offshore wind turbines sea"],
    "nuclear-uhv": ["nuclear power plant cooling towers", "high voltage power transmission towers"],
    "aluminum-copper": ["aluminum smelting factory", "molten metal foundry"],
    "rubber-tires": ["new car tires factory", "tire manufacturing plant"],
    "paper-packaging": ["paper mill rolls factory", "papermaking machine rolls"],
    "laser-additive": ["CNC laser cutting steel sparks", "metal 3D printing"],
    "instruments-sensors": ["modern electronics laboratory", "semiconductor testing equipment"],
    "agri-machinery": ["modern combine harvester field", "agricultural tractor modern"],
    "general-machinery": ["industrial steam turbine", "industrial water pump station"],
    "auto-parts-adas": ["car engine assembly factory", "automotive robotic welding"],
    "uav-low-altitude": ["quadcopter drone flying sky", "DJI drone flight"],
    "consumer-electronics": ["smartphone assembly line", "printed circuit board manufacturing"],
    "textile-apparel": ["modern textile weaving factory", "industrial weaving looms"],
    "smart-appliances": ["modern smart kitchen", "automated home appliance factory"],
    "furniture-home": ["modern woodworking workshop CNC", "modern living room interior"],
    "food-beverages": ["beverage bottling line factory", "automated food factory"],
    "baijiu-brewing": ["Kweichow Moutai", "Chinese baijiu distillery"],
    "tcm-herbs": ["Chinese medicinal herbs", "ginseng traditional Chinese medicine"],
    "finance-capital": ["Shanghai Lujiazui skyline night", "Pudong skyline Shanghai"],
    "express-logistics": ["cargo aircraft freighter airport", "automated parcel sorting center"],
    "culture-tourism": ["Guilin Li River karst mountains", "Zhangjiajie Wulingyuan China"],
    "film-gaming": ["film production studio camera", "esports tournament arena"],
}


def clean(s):
    return re.sub(r"\s+", " ", TAG_RE.sub("", s or "")).strip()


def score_candidate(title, desc, w, h):
    text = f"{title} {desc}"
    if BAD_RE.search(text):
        return -100
    ratio = w / max(h, 1)
    if ratio < 1.25 or ratio > 2.15 or w < 900 or h < 500:
        return -50
    score = 0
    if 1.4 <= ratio <= 1.85:
        score += 20
    if w >= 1200:
        score += 10
    if re.search(r"(china|chinese|shanghai|shenzhen|beijing|hangzhou|guilin|zhangjiajie|xinjiang|ordos|sichuan|guangdong)", text, re.I):
        score += 25
    if re.search(r"(modern|factory|plant|industrial|line|aerial)", text, re.I):
        score += 10
    return score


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
                infos = p.get("imageinfo") or []
                if not infos:
                    continue
                info = infos[0]
                if info.get("mime") != "image/jpeg":
                    continue
                w, h = info.get("width", 0), info.get("height", 0)
                dl = info.get("thumburl") or info.get("url")
                if not dl:
                    continue
                with lock:
                    if dl in used_urls:
                        continue
                meta = info.get("extmetadata") or {}
                desc = clean((meta.get("ImageDescription") or {}).get("value", ""))[:200]
                sc = score_candidate(title, desc, w, h)
                if sc > 0:
                    candidates.append((sc, {
                        "url": dl,
                        "artist": clean((meta.get("Artist") or {}).get("value", "Wikimedia Commons"))[:80],
                        "license": clean((meta.get("LicenseShortName") or {}).get("value", "CC BY-SA"))[:40],
                        "title": title[:100],
                        "w": w, "h": h,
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
                out_p = os.path.join(PHOTOS_DIR, f"{slug}.jpg")
                open(out_p, "wb").write(raw)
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
    print("Done updating photo_credits.json", flush=True)


if __name__ == "__main__":
    main()
