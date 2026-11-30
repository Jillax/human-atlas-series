#!/usr/bin/env python3
"""Audit: (1) missing Chinese translations (2) current hubs vs OpenAlex 1950-2024 hist top8."""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apply_quant_institutions import INST_ZH_MAP, MERGE_ALIAS, format_inst
from refine_quant_institutions import is_valid_inst_v2, CS_AREAS
from fields_catalog_v5 import FIELDS_V5

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "web" / "data" / "cache_60"
META = json.loads((ROOT / "scripts" / "cache_rankings" / "openalex_inst_meta.json").read_text(encoding="utf-8"))
DATA = json.loads((ROOT / "web" / "data" / "full_60_data.json").read_text(encoding="utf-8"))
OA_RECENT = json.loads((ROOT / "scripts" / "cache_rankings" / "openalex_recent_2016_2025.json").read_text(encoding="utf-8"))

CJK = re.compile(r"[\u4e00-\u9fff]")
LATIN = re.compile(r"[A-Za-z]{6,}")


def hist_top8(field):
    hist = defaultdict(lambda: {"c": 0, "cc": ""})
    for cs in field["cache_slugs"]:
        p = CACHE / f"{cs}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        for g in d.get("inst_groups", []):
            iid = (g.get("key") or "").split("/")[-1]
            m = META.get(iid, {})
            nm = MERGE_ALIAS.get(m.get("display_name", ""), m.get("display_name", iid))
            if not nm or not is_valid_inst_v2(nm, iid, m):
                continue
            hist[nm]["c"] += g.get("count", 0)
            if not hist[nm]["cc"]:
                hist[nm]["cc"] = m.get("country_code", "")
    ranked = sorted(hist.items(), key=lambda x: -x[1]["c"])
    labels = [format_inst(n, v["cc"]) for n, v in ranked[:8]]
    ca = sorted([(n, v) for n, v in hist.items() if v["cc"] == "CA"], key=lambda x: -x[1]["c"])
    return labels, ca, ranked


def main():
    print("=== 1. 缺译名 / 纯英文条目（左栏院校 + 右栏产业）===")
    missing = []
    for f in DATA["fields"]:
        for col, key in (("hubs", "science_hubs"), ("giants", "industry_giants")):
            for item in f.get(key) or []:
                if not CJK.search(item) or (LATIN.search(item.split("(")[0]) and not CJK.search(item.split("(")[0])):
                    # flag if the name part before (cc) has no CJK
                    name = item.split("(")[0].strip()
                    if not CJK.search(name):
                        missing.append((f["index"], f["name_zh"], col, item))
    if not missing:
        print("  全部左栏院校都有汉字译名。")
    else:
        for idx, zh, col, item in missing:
            print(f"  [{idx}] {zh} / {col}: {item}")
    print(f"  count={len(missing)}")

    print("\n=== 2. 非 CS 领域：现行榜 vs OpenAlex 1950–2024 硬指标 Top 8 ===")
    by_slug = {f["slug"]: f for f in FIELDS_V5}
    big = []
    ca_miss = []
    for f in DATA["fields"]:
        slug = f["slug"]
        cfg = by_slug[slug]
        cur = f.get("science_hubs") or []
        hist_labels, ca, ranked = hist_top8(cfg)
        if slug in CS_AREAS:
            continue
        n_overlap = len(set(cur) & set(hist_labels))
        jacc = n_overlap / max(1, len(set(cur) | set(hist_labels)))
        entered = [x for x in hist_labels if x not in set(cur)]
        left = [x for x in cur if x not in set(hist_labels)]
        ca_in_cur = any("(加)" in x for x in cur)
        ca_should = ca and ca[0][1]["c"] >= (ranked[7][1]["c"] if len(ranked) > 7 else 0)
        if ca and ca_should and not ca_in_cur:
            ca_miss.append((f["index"], f["name_zh"], ca[0][0], ca[0][1]["c"], hist_labels))
        if jacc < 0.75 or entered:
            big.append((jacc, f["index"], f["name_zh"], slug, cur, hist_labels, entered, left, n_overlap))

    big.sort()
    print(f"  fields where hist Top8 differs: {len(big)} / {72 - 9}")
    for jacc, idx, zh, slug, cur, hist, entered, left, ov in big:
        if ov == 8 and not entered and not left:
            continue
        print(f"\n  [{idx}] {zh}  overlap={ov}/8  jaccard={jacc:.2f}")
        print(f"    现: {' · '.join(cur)}")
        print(f"    硬: {' · '.join(hist)}")
        if entered:
            print(f"    硬指标新进: {' · '.join(entered)}")
        if left:
            print(f"    将被挤出: {' · '.join(left)}")

    print("\n=== 3. 加拿大院校按硬指标应进 Top8、但现行榜没有 ===")
    if not ca_miss:
        print("  无")
    else:
        for idx, zh, name, cnt, hist in ca_miss:
            print(f"  [{idx}] {zh}: {name} hist={cnt}  → 硬指标榜含: {[x for x in hist if '(加)' in x]}")


if __name__ == "__main__":
    main()
