#!/usr/bin/env python3
"""Map reused photos to renamed slugs and fetch 5 new HD photos for the 60-industry expansion."""
import json
import os
import re
import shutil
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHOTOS_DIR = os.path.join(ROOT, "web", "assets", "photos")
CREDITS_PATH = os.path.join(ROOT, "web", "data", "photo_credits.json")
API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "ChinaIndustryAtlasHD/2.1 (https://commons.wikimedia.org; educational)"}
BAD_RE = re.compile(r"(diagram|chart|flow|schema|logo|map|icon|vector|graph|plot|flag|text|pdf)", re.I)
TAG_RE = re.compile(r"<[^>]+>")

credits = json.load(open(CREDITS_PATH, encoding="utf-8"))

# 1. Reuse already-downloaded matching photos for renamed slugs
REUSE_MAP = {
    "rubber-tires": "tires-paper",
    "agri-machinery": "agri-general-machinery",
    "smallgoods-toys": "furniture-smallgoods",
    "medical-devices": "tcm-medtech",
}
for new_s, old_s in REUSE_MAP.items():
    src = os.path.join(PHOTOS_DIR, f"{old_s}.jpg")
    dst = os.path.join(PHOTOS_DIR, f"{new_s}.jpg")
    if os.path.exists(src) and not os.path.exists(dst):
        shutil.copy2(src, dst)
    if old_s in credits:
        c = dict(credits[old_s])
        c["file"] = f"./assets/photos/{new_s}.jpg"
        credits[new_s] = c

# 2. Fetch 5 brand-new unique HD JPEG photos
NEW_TARGETS = {
    "paper-packaging": ["paper mill rolls", "papermaking machine"],
    "general-machinery": ["industrial pump turbine", "industrial valves pipes"],
    "furniture-home": ["furniture factory woodworking", "modern living room sofa"],
    "tcm-herbs": ["Chinese herbs medicine", "dried medicinal herbs"],
    "express-logistics": ["cargo plane freight", "delivery van logistics"],
}

used_urls = {v.get("url") for v in credits.values() if v.get("url")}

def clean(s):
    return re.sub(r"\s+", " ", TAG_RE.sub("", s or "")).strip()

for slug, queries in NEW_TARGETS.items():
    found = None
    for q in queries:
        try:
            url = f"{API}?{urllib.parse.urlencode({'action':'query','format':'json','generator':'search','gsrnamespace':'6','gsrsearch':f'{q} filetype:bitmap','gsrlimit':'15','prop':'imageinfo','iiprop':'url|size|mime|extmetadata','iiurlwidth':'1200'})}"
            req = urllib.request.Request(url, headers=HEADERS)
            data = json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))
            pages = sorted((data.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 999))
            for p in pages:
                t = p.get("title", "")
                if BAD_RE.search(t): continue
                infos = p.get("imageinfo") or []
                if not infos: continue
                info = infos[0]
                if info.get("mime") != "image/jpeg": continue
                w, h = info.get("width", 0), info.get("height", 0)
                if w < 800 or h < 450 or w / max(h, 1) < 1.25: continue
                dl = info.get("thumburl") or info.get("url")
                if not dl or dl in used_urls: continue
                meta = info.get("extmetadata") or {}
                found = {
                    "url": dl,
                    "artist": clean((meta.get("Artist") or {}).get("value", "Wikimedia Commons"))[:80],
                    "license": clean((meta.get("LicenseShortName") or {}).get("value", "CC BY-SA"))[:40],
                    "title": t.replace("File:", "")[:100],
                }
                break
        except Exception:
            continue
        if found:
            break
    if found:
        for att in range(3):
            try:
                raw = urllib.request.urlopen(urllib.request.Request(found["url"], headers=HEADERS), timeout=25).read()
                if len(raw) > 10000:
                    open(os.path.join(PHOTOS_DIR, f"{slug}.jpg"), "wb").write(raw)
                    credits[slug] = {"file": f"./assets/photos/{slug}.jpg", **found}
                    used_urls.add(found["url"])
                    print(f"[SAVED] {slug} ({len(raw)//1024} KB) -> {found['title'][:50]}")
                    break
            except Exception as e:
                print(f"[RETRY {att+1}] {slug}: {e}")
                time.sleep(1.0)
    else:
        print(f"[MISS] {slug}")
    time.sleep(0.3)

json.dump(credits, open(CREDITS_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("Credits updated successfully.")
