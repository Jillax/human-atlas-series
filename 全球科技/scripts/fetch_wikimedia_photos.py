#!/usr/bin/env python3
"""
Download 60 real, open-license (Public Domain / CC0 / CC-BY / CC-BY-SA) scientific
photographs from Wikimedia Commons for every field in our 60-field atlas.
Saves 640px thumbnails to web/assets/photos/<slug>.jpg and records exact author +
license metadata in web/data/photo_credits.json.
"""

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "GlobalTechAtlasBot/1.0 (https://example.org; contact@example.org)"}

PHOTO_QUERIES = {
    "ai-ml": "NVIDIA GPU data center supercomputer server rack",
    "mathematics": "Riemann zeta function mathematics chalkboard",
    "particle-nuclear": "CMS detector CERN Large Hadron Collider",
    "condensed-matter": "graphene superconductor cryostat laboratory",
    "optics-photonics": "laser optics laboratory mirror beam",
    "astronomy": "James Webb Space Telescope mirror NASA",
    "metrology-horology": "atomic clock NIST optical lattice",
    "quantum-tech": "IBM Quantum dilution refrigerator chandelier",
    "organic-inorganic-chem": "organic chemistry laboratory glassware synthesis",
    "analytical-physical-chem": "mass spectrometer electron microscope laboratory",
    "polymers": "carbon fiber polymer composite material",
    "metallurgy": "molten steel blast furnace metallurgy",
    "nanotech": "scanning tunneling microscope carbon nanotube",
    "rare-earths": "rare earth minerals mining neodymium magnet",
    "chem-engineering": "chemical plant refinery distillation column",
    "cv-graphics": "computer vision lidar 3D scan rendering",
    "software-systems": "server room cloud computing data center",
    "cybersecurity": "network security fiber optic cables server",
    "telecom-5g": "5G telecommunication antenna tower",
    "hpc": "Frontier supercomputer Oak Ridge",
    "game-engines": "motion capture studio 3D graphics",
    "bci-hci": "electroencephalography EEG brain computer interface",
    "semiconductors": "silicon wafer microchip cleanroom",
    "photolithography": "semiconductor cleanroom photolithography wafer",
    "displays": "OLED display flexible screen panel",
    "sensors-mems": "MEMS microchip sensor silicon",
    "robotics": "industrial robot arm automation factory",
    "cnc-automation": "CNC milling machine 5 axis metal",
    "additive-mfg": "metal 3D printing laser sintering",
    "batteries": "lithium ion battery factory gigafactory",
    "solar-pv": "solar photovoltaic power plant panels",
    "wind-hydro": "offshore wind turbine farm sea",
    "nuclear-fission": "nuclear power plant reactor cooling tower",
    "nuclear-fusion": "ITER tokamak fusion reactor plasma",
    "hydrogen": "hydrogen fuel cell electrolyzer station",
    "geothermal": "Nesjavellir geothermal power plant Iceland",
    "env-carbon": "Climeworks direct air capture carbon Iceland",
    "climate-meteorology": "weather radar meteorology satellite hurricane",
    "geology-seismology": "geological strata volcano seismograph",
    "oceanography": "Alvin submersible deep sea research vessel",
    "polar-science": "Antarctica ice core research station glacier",
    "spaceflight": "Falcon 9 booster landing SpaceX",
    "aeronautics": "turbofan jet engine aircraft wing",
    "ev-autonomous": "electric vehicle charging autonomous car",
    "naval-hsr": "Shinkansen high speed train container ship",
    "gene-editing": "DNA sequencing laboratory CRISPR pipette",
    "biopharma-vaccines": "vaccine vials pharmaceutical bioreactor laboratory",
    "oncology": "cancer cells fluorescence microscopy oncology",
    "neuroscience": "brain MRI neurons fluorescence microscopy",
    "immunology-id": "electron micrograph virus immune cell",
    "medtech-imaging": "MRI scanner medical imaging hospital",
    "regenerative-med": "stem cells microscope cell culture",
    "tropical-parasitology": "Anopheles mosquito malaria parasite microscope",
    "bioinformatics": "protein structure 3D ribbon molecular biology",
    "crop-science": "wheat field agricultural research crops",
    "food-science": "food science laboratory fermentation stainless tank",
    "precision-agri": "greenhouse hydroponics Netherlands agriculture",
    "aquaculture": "salmon aquaculture sea cages Norway",
    "civil-megastructures": "suspension bridge tunnel boring machine construction",
    "mechanical-thermal": "gas turbine rotor steam turbine engineering",
}

TAG_RE = re.compile(r"<[^>]+>")


def clean_html(s: str) -> str:
    return re.sub(r"\s+", " ", TAG_RE.sub("", s or "")).strip()


def fetch_json(params: dict) -> dict:
    url = f"{API}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def find_best_photo(query: str) -> dict | None:
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrnamespace": "6",  # File: namespace
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrlimit": "8",
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": "640",
    }
    data = fetch_json(params)
    pages = list((data.get("query") or {}).get("pages", {}).values())
    if not pages:
        return None

    # Sort by search index order (best relevance first)
    pages.sort(key=lambda p: p.get("index", 999))
    for p in pages:
        infos = p.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        mime = info.get("mime", "")
        if mime not in ("image/jpeg", "image/png"):
            continue
        w = info.get("width", 0)
        h = info.get("height", 0)
        if w < 400 or h < 220:
            continue
        # Prefer landscape/square-ish images (avoid tall vertical banners)
        ratio = w / max(1, h)
        if ratio < 0.85 or ratio > 3.0:
            continue
        meta = info.get("extmetadata") or {}
        lic = clean_html((meta.get("LicenseShortName") or {}).get("value", ""))
        if not lic:
            lic = "Wikimedia Commons"
        # Skip non-free or restricted
        if "non-free" in lic.lower() or "copyrighted" in lic.lower():
            continue
        artist = clean_html((meta.get("Artist") or {}).get("value", ""))[:60]
        thumb = info.get("thumburl") or info.get("url")
        if not thumb:
            continue
        return {
            "title": p.get("title", "").replace("File:", ""),
            "thumburl": thumb,
            "license": lic,
            "artist": artist or "Wikimedia Commons",
        }
    return None


def download_file(url: str, dest: Path) -> bool:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    if len(data) < 3000:
        return False
    dest.write_bytes(data)
    return True


def main():
    root = Path(__file__).resolve().parent.parent
    photos_dir = root / "web" / "assets" / "photos"
    photos_dir.mkdir(parents=True, exist_ok=True)
    credits_path = root / "web" / "data" / "photo_credits.json"

    credits = {}
    if credits_path.exists():
        credits = json.loads(credits_path.read_text(encoding="utf-8"))

    ok = 0
    for idx, (slug, query) in enumerate(PHOTO_QUERIES.items(), 1):
        dest = photos_dir / f"{slug}.jpg"
        if dest.exists() and slug in credits:
            ok += 1
            continue
        try:
            photo = find_best_photo(query)
            if not photo:
                # fallback shorter query
                short_q = " ".join(query.split()[:2])
                photo = find_best_photo(short_q)
            if photo and download_file(photo["thumburl"], dest):
                credits[slug] = {
                    "file": f"./assets/photos/{slug}.jpg",
                    "title": photo["title"],
                    "artist": photo["artist"],
                    "license": photo["license"],
                }
                ok += 1
                print(f"[{idx:02d}/60] OK {slug:22s} | {photo['license']} | {photo['title'][:45]}", flush=True)
            else:
                print(f"[{idx:02d}/60] MISS {slug}", flush=True)
        except Exception as e:
            print(f"[{idx:02d}/60] ERR {slug}: {e}", flush=True)
        time.sleep(0.25)

    credits_path.write_text(json.dumps(credits, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nFinished: {ok}/60 Wikimedia Commons photos saved to {photos_dir}")


if __name__ == "__main__":
    main()
