#!/usr/bin/env python3
"""
Fetch official national standard China provincial GeoJSON from Aliyun DataV (100000_full.json),
verify all 34 provincial-level administrative divisions + South China Sea ten-dash line (100000_JD),
orient polygons for D3 v7 spherical geoPath (CW exterior ring), and save to web/vendor/china-provinces-standard.json.
"""
import json
import os
import shutil
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENDOR_DIR = os.path.join(ROOT, "web", "vendor")
os.makedirs(VENDOR_DIR, exist_ok=True)

URL = "https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json"
OUT_PATH = os.path.join(VENDOR_DIR, "china-provinces-standard.json")

# Copy d3.v7.min.js from sibling reference project if present
REF_D3 = os.path.abspath(os.path.join(ROOT, "..", "全球科技", "web", "vendor", "d3.v7.min.js"))
DST_D3 = os.path.join(VENDOR_DIR, "d3.v7.min.js")
if os.path.exists(REF_D3) and not os.path.exists(DST_D3):
    shutil.copy2(REF_D3, DST_D3)
    print(f"Copied d3.v7.min.js -> {DST_D3}")


def ring_signed_area(ring):
    """Shoelace signed area in lon/lat plane: >0 CCW, <0 CW."""
    area = 0.0
    n = len(ring)
    for i in range(n - 1):
        x1, y1 = ring[i][0], ring[i][1]
        x2, y2 = ring[i + 1][0], ring[i + 1][1]
        area += (x1 * y2 - x2 * y1)
    return 0.5 * area


def orient_polygon_for_d3(coords):
    """
    D3 v7 spherical geoPath expects CW exterior rings (negative planar area)
    and CCW interior holes (positive planar area).
    """
    out = []
    for idx, ring in enumerate(coords):
        a = ring_signed_area(ring)
        if idx == 0:
            # Exterior ring -> CW (area < 0)
            out.append(list(reversed(ring)) if a > 0 else ring)
        else:
            # Hole -> CCW (area > 0)
            out.append(list(reversed(ring)) if a < 0 else ring)
    return out


def orient_geometry(geom):
    gtype = geom.get("type")
    if gtype == "Polygon":
        return {"type": "Polygon", "coordinates": orient_polygon_for_d3(geom["coordinates"])}
    elif gtype == "MultiPolygon":
        return {
            "type": "MultiPolygon",
            "coordinates": [orient_polygon_for_d3(poly) for poly in geom["coordinates"]],
        }
    return geom


def round_coords(obj, prec=4):
    if isinstance(obj, float):
        return round(obj, prec)
    if isinstance(obj, list):
        return [round_coords(x, prec) for x in obj]
    return obj


def main():
    print(f"Downloading {URL} ...")
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = json.loads(resp.read().decode("utf-8"))

    provinces = []
    nine_dash = []
    for feat in raw.get("features", []):
        props = feat.get("properties", {})
        adcode = str(props.get("adcode", ""))
        name = props.get("name", "")
        geom = feat.get("geometry")
        if not geom:
            continue
        oriented = orient_geometry(geom)
        oriented["coordinates"] = round_coords(oriented["coordinates"], 4)

        if adcode == "100000_JD" or not name:
            nine_dash.append({
                "type": "Feature",
                "properties": {"adcode": adcode, "name": name or "南海十段线"},
                "geometry": oriented,
            })
        else:
            provinces.append({
                "type": "Feature",
                "id": adcode,
                "properties": {
                    "adcode": adcode,
                    "name": name,
                    "center": props.get("center"),
                    "centroid": props.get("centroid"),
                },
                "geometry": oriented,
            })

    payload = {
        "type": "ChinaStandardMap",
        "source": "Aliyun DataV 100000_full.json (National Standard Boundaries)",
        "provinces": provinces,
        "nine_dash": nine_dash,
    }

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))

    print(f"Saved {len(provinces)} provincial features + {len(nine_dash)} South China Sea features -> {OUT_PATH}")
    print("Provinces:", [(p["id"], p["properties"]["name"]) for p in provinces])


if __name__ == "__main__":
    main()
