#!/usr/bin/env python3
"""Audit Codex/Grok scraped quantitative data and full_60_data.json health."""
import json
import os
import time
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = os.path.join(ROOT, "scripts", "parts")

print("=== RECENTLY MODIFIED FILES (TOP 15) ===")
all_files = []
for dp, _, fns in os.walk(ROOT):
    if any(x in dp for x in ("photos", "preview", "__pycache__")):
        continue
    for fn in fns:
        if fn.endswith((".json", ".py", ".md", ".js", ".css")):
            fp = os.path.join(dp, fn)
            all_files.append((os.path.getmtime(fp), os.path.getsize(fp), os.path.relpath(fp, ROOT)))
for mt, sz, rel in sorted(all_files, reverse=True)[:15]:
    print(f"  {time.strftime('%m-%d %H:%M', time.localtime(mt))} | {sz:>8}B | {rel}")

print("\n=== QUANT OVERRIDE COVERAGE ===")
covered = {}
for fn in [*(f"grok_quant_{i}.json" for i in range(1, 5)), "codex_quant.json", "codex_fix_13.json"]:
    if os.path.exists(os.path.join(PARTS, fn)):
        p = os.path.join(PARTS, fn)
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception as e:
            print(f"  [ERR] {fn}: {e}")
            continue
        if isinstance(d, dict):
            print(f"  {fn:<24}: {len(d):>2} keys -> {list(d.keys())[:6]}")
            if fn != "codex_raw_2024.json":
                for k in d:
                    covered[k] = fn

full = json.load(open(os.path.join(ROOT, "web", "data", "full_60_data.json"), encoding="utf-8"))
print(f"\n=== FULL_60_DATA.JSON AUDIT ({len(full['fields'])} fields) ===")
anomalies = []
unaudited = []
for f in full["fields"]:
    slug = f["slug"]
    k = f["kpis"]
    p_cnt = len(f["provinces"])
    reg_sum = round(sum(f["regions"].values()), 1)
    src_tag = covered.get(slug, "INITIAL")
    if src_tag == "INITIAL":
        unaudited.append(f"{f['index']}-{f['name_zh']}")
    if p_cnt < 8 or abs(reg_sum - 100.0) > 1.5 or k["top_prov_share"] <= 0:
        anomalies.append(f"{f['index']} {f['name_zh']}: provs={p_cnt}, reg_sum={reg_sum}%, top1={k['top_prov_zh']} {k['top_prov_share']}%")
    print(f"  {f['index']} [{src_tag:<17}] {f['name_zh']:<11} | Top1:{k['top_prov_zh']:<3} {k['top_prov_share']:>4.1f}% | 省数:{p_cnt:>2} | {f['metric_label'][:30]}")

print(f"\n=== SUMMARY ===")
catalog_slugs = {f["slug"] for f in full["fields"]}
print(f"Entries with quant overrides : {len(catalog_slugs & set(covered))} / 60")
print(f"Anomalies detected           : {len(anomalies)}")
for a in anomalies:
    print("  !", a)
print(f"Still on INITIAL quant ({len(unaudited)}):")
print("  " + ", ".join(unaudited))
sys.exit(1 if anomalies or unaudited else 0)
