#!/usr/bin/env python3
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apply_quant_institutions import format_inst, MERGE_ALIAS
from refine_quant_institutions import is_valid_inst_v2, CS_AREAS
from fields_catalog_v5 import FIELDS_V5

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "web" / "data" / "cache_60"
META = json.loads((ROOT / "scripts" / "cache_rankings" / "openalex_inst_meta.json").read_text(encoding="utf-8"))
CUR = json.loads((ROOT / "scripts" / "cache_rankings" / "quant_top8_all72.json").read_text(encoding="utf-8"))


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
    return ranked, hist


def main():
    print("=== CS fields: OpenAlex 1950-2024 hist top8 vs current ===")
    for f in FIELDS_V5:
        slug = f["slug"]
        if slug not in CS_AREAS:
            continue
        ranked, hist = hist_top8(f)
        print(f"\n[{f['index']}] {f['name_zh']} ({slug})")
        print("  NEW hist:", " · ".join(f"{format_inst(n, v['cc'])} {v['c']}" for n, v in ranked[:8]))
        print("  OLD csr :", " · ".join(x["label"] for x in CUR[slug]["top8"]))
        ca = sorted([(n, v) for n, v in hist.items() if v["cc"] == "CA"], key=lambda x: -x[1]["c"])
        if ca:
            print("  CA inst:", ", ".join(f"{n} {v['c']}" for n, v in ca[:5]))


if __name__ == "__main__":
    main()
