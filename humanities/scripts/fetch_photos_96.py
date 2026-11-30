#!/usr/bin/env python3
"""Download open-license wide banners for the 36 fields added in catalog_96.py.

Reuses the Wikimedia search and license checks from fetch_humanities_photos.py.
Existing credits and files for the legacy 60 fields are left in place.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import fetch_humanities_photos as ph
from catalog_96 import NEW_36_FIELDS

FALLBACKS = {
    "formal-logic": ["University of Vienna", "Princeton Institute for Advanced Study"],
    "classics-ancient-history": ["Roman Forum", "Colosseum Rome", "Acropolis Athens"],
    "cold-war-contemporary-history": ["Berlin Wall", "Checkpoint Charlie Berlin"],
    "sociolinguistics-pragmatics": ["Oxford Bodleian Library", "conversation cafe"],
    "applied-linguistics-sla": ["language classroom", "university lecture hall"],
    "computational-corpus-linguistics": ["computer laboratory university", "server room"],
    "aesthetics-art-theory": ["Uffizi Gallery Florence", "art museum gallery"],
    "visual-design-photo-fashion": ["photography studio", "Bauhaus Dessau"],
    "theatre-dance-performing-arts": ["La Scala Milan", "theatre stage curtains", "Royal Opera House"],
    "public-economics-taxation": ["treasury building", "parliament interior"],
    "labor-economics-human-capital": ["factory workers", "university graduation"],
    "environmental-climate-economics": ["wind turbines landscape", "solar farm"],
    "organizational-behavior-theory": ["office building atrium", "university business school"],
    "marketing-consumer-behavior": ["department store interior", "shopping street"],
    "accounting-corporate-governance": ["stock exchange interior", "ledger books archive"],
    "operations-supply-chain": ["container port", "shipping containers"],
    "innovation-entrepreneurship": ["startup office", "university science park"],
    "geopolitics-strategic-studies": ["United Nations Headquarters", "war room map"],
    "global-governance-orgs": ["United Nations General Assembly", "Palais des Nations"],
    "peace-conflict-studies": ["Peace Palace The Hague", "olive branch sculpture"],
    "constitutional-admin-law": ["Supreme Court building", "US Supreme Court"],
    "civil-commercial-corporate-law": ["courthouse columns", "law library"],
    "intellectual-property-law": ["patent office", "library reading room"],
    "criminal-law-criminology": ["Old Bailey London", "courthouse"],
    "social-policy-welfare-work": ["public housing", "welfare office"],
    "medical-sociology-health-humanities": ["hospital exterior", "World Health Organization Geneva"],
    "human-economic-geography": ["aerial city river port", "terraced fields"],
    "migration-mobility-geography": ["airport terminal", "train station concourse"],
    "area-studies-civilizations": ["SOAS London", "university courtyard"],
    "personality-psychometrics": ["psychology laboratory", "university library"],
    "education-philosophy-curriculum": ["classroom blackboard", "school building"],
    "higher-education-studies": ["university campus quad", "Harvard Yard"],
    "comparative-education-policy": ["UNESCO headquarters Paris", "schoolchildren classroom"],
    "learning-sciences-edtech": ["computer classroom", "students laptops library"],
    "strategic-comm-advertising-pr": ["Madison Avenue", "Times Square billboards"],
    "library-info-scientometrics": ["Library of Congress", "reading room library"],
}


def variants(slug: str, primary: str) -> list[str]:
    out = [primary]
    words = primary.split()
    if len(words) > 4:
        out.append(" ".join(words[:4]))
    if len(words) > 3:
        out.append(" ".join(words[:3]))
    for fb in FALLBACKS.get(slug, []):
        if fb not in out:
            out.append(fb)
    return out


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    photos_dir = root / "web" / "assets" / "photos"
    credits_path = root / "web" / "data" / "photo_credits.json"
    photos_dir.mkdir(parents=True, exist_ok=True)
    credits = json.loads(credits_path.read_text(encoding="utf-8")) if credits_path.exists() else {}
    used = {v.get("title", "") for v in credits.values() if isinstance(v, dict)}
    proxy = ph.get_system_proxy()
    session = ph.build_session()
    print(f"Proxy detected: {proxy or 'none'}", flush=True)
    ok = 0
    misses = []
    total = len(NEW_36_FIELDS)
    for idx, field in enumerate(NEW_36_FIELDS, 1):
        slug = field["slug"]
        dest = photos_dir / f"{slug}.jpg"
        if dest.exists() and dest.stat().st_size > ph.MIN_BYTES and slug in credits:
            ok += 1
            print(f"[{idx:02d}/{total}] SKIP {slug}", flush=True)
            continue
        downloaded = False
        for q in variants(slug, field["photo_query"]):
            try:
                candidates = ph.search_candidates(session, q, proxy, used)
            except Exception as exc:
                print(f"  [!] search {slug} ({q}): {exc}", flush=True)
                time.sleep(1.0)
                continue
            for cand in candidates:
                try:
                    data = ph.http_get_bytes(session, cand["thumburl"], proxy, timeout=30)
                    if not ph.is_valid_jpeg(data):
                        continue
                    dest.write_bytes(data)
                    credits[slug] = {
                        "file": f"./assets/photos/{slug}.jpg",
                        "title": cand["title"],
                        "artist": cand["artist"],
                        "license": cand["license"],
                    }
                    used.add(cand["title"])
                    credits_path.write_text(json.dumps(credits, ensure_ascii=False, indent=2), encoding="utf-8")
                    ok += 1
                    downloaded = True
                    ratio = cand["width"] / max(1, cand["height"])
                    print(
                        f"[{idx:02d}/{total}] OK   {slug:36s} | {len(data)//1024:3d}KB | {ratio:.2f} | {cand['license']}",
                        flush=True,
                    )
                    break
                except Exception as exc:
                    print(f"  [!] dl {slug}: {exc}", flush=True)
                    time.sleep(0.4)
            if downloaded:
                break
            time.sleep(0.3)
        if not downloaded:
            misses.append(slug)
            print(f"[{idx:02d}/{total}] MISS {slug}", flush=True)
        time.sleep(0.35)
    print(f"\nFinished: {ok}/{total}", flush=True)
    if misses:
        print("Misses:", ", ".join(misses), flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
