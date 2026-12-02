#!/usr/bin/env python3
"""
Master Assembler for 《中国各产业版图分布图谱》 (8 Sectors x 60 Core Industries).
Merges original 52 industries + 8 cleanly separated industries from split_8_extra.json,
validates zero slashes, normalizes 34-province shares to 100.0%, attaches HD photo credits,
and writes web/data/full_60_data.json.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from catalog_60 import INDUSTRIES_60, PROVINCE_META, SECTORS_60

PARTS_DIR = os.path.join(ROOT, "scripts", "parts")
OUT_PATH = os.path.join(ROOT, "web", "data", "full_60_data.json")


def load_merged(filenames):
    merged = {}
    for fn in filenames:
        p = os.path.join(PARTS_DIR, fn)
        with open(p, "r", encoding="utf-8") as f:
            merged.update(json.load(f))
    return merged


def compute_bins(prov_shares):
    vals = sorted([v for v in prov_shares.values() if v > 0])
    if not vals:
        return [[0, 100]]
    mx = max(vals)
    if mx > 50:
        cuts = [1.0, 4.0, 10.0, 25.0, round(mx + 0.5, 1)]
    elif mx > 25:
        cuts = [1.0, 3.0, 8.0, 18.0, round(mx + 0.5, 1)]
    else:
        cuts = [0.5, 2.0, 5.0, 12.0, max(15.0, round(mx + 0.5, 1))]
    bins = []
    prev = 0.0
    for c in cuts:
        bins.append([int(round(prev * 100)), int(round(c * 100))])
        prev = c
    return bins


def main():
    quant_all = load_merged(["quant_A.json", "quant_B.json", "quant_C.json", "quant_D.json"])
    hubs_all = load_merged(["hubs_AB.json", "hubs_CD.json"])
    narr_all = load_merged(["narrative_AB.json", "narrative_CD.json"])

    # Overlay the 8 cleanly separated industries
    split_extra = json.load(open(os.path.join(PARTS_DIR, "split_8_extra.json"), encoding="utf-8"))
    for slug, block in split_extra.items():
        quant_all[slug] = block["quant"]
        hubs_all[slug] = {"hubs": block["hubs"], "giants": block["giants"]}
        narr_all[slug] = block["narrative"]

    # Audited official shares override earlier quant files.
    for i in range(1, 5):
        grok_path = os.path.join(PARTS_DIR, f"grok_quant_{i}.json")
        if os.path.exists(grok_path):
            with open(grok_path, "r", encoding="utf-8") as f:
                quant_all.update(json.load(f))

    codex_path = os.path.join(PARTS_DIR, "codex_quant.json")
    if os.path.exists(codex_path):
        with open(codex_path, "r", encoding="utf-8") as f:
            quant_all.update(json.load(f))

    # Task-specific corrections are the final quantitative overlay. The other
    # 47 entries must remain unchanged, including their existing metrics.
    fix_path = os.path.join(PARTS_DIR, "codex_fix_13.json")
    allowed_fixes = {
        "culture-tourism", "food-beverages", "furniture-home", "tcm-herbs",
        "rare-earth-minerals", "high-speed-rail", "uav-low-altitude",
        "film-gaming", "compute-east-west", "smallgoods-toys",
        "expo-dutyfree", "commercial-space", "laser-additive",
    }
    fixes = {}
    if os.path.exists(fix_path):
        with open(fix_path, "r", encoding="utf-8") as f:
            fixes = json.load(f)
        assert set(fixes) <= allowed_fixes, "Correction overlay touches locked entries"
        quant_all.update(fixes)

    photos_path = os.path.join(ROOT, "web", "data", "photo_credits.json")
    photos_map = json.load(open(photos_path, encoding="utf-8")) if os.path.exists(photos_path) else {}

    fields = []
    leader_counts = {}
    missing = []

    for spec in INDUSTRIES_60:
        slug = spec["slug"]
        q = quant_all.get(slug)
        h = hubs_all.get(slug)
        n = narr_all.get(slug)
        if not q or not h or not n:
            missing.append((slug, bool(q), bool(h), bool(n)))
            continue

        provs_raw = {k.upper(): float(v) for k, v in q["provinces"].items() if k.upper() in PROVINCE_META and float(v) > 0}
        total = sum(provs_raw.values()) or 100.0
        if q.get("share_basis") == "national_total":
            assert 0 < total <= 100.01, (slug, total)
            provs_norm = {k: round(v, 2) for k, v in provs_raw.items()}
        else:
            provs_norm = {k: round(v / total * 100.0, 2) for k, v in provs_raw.items()}

        provinces_by_adcode = {}
        region_sums = {r: 0.0 for r in ["华东", "华南", "华北", "华中", "西南", "西北", "东北"]}
        ranked = []

        for code, share in provs_norm.items():
            adcode, name_zh, short_zh, region = PROVINCE_META[code]
            provinces_by_adcode[adcode] = int(round(share * 100))
            region_sums[region] = round(region_sums[region] + share, 2)
            ranked.append({
                "code": code,
                "adcode": adcode,
                "name_zh": name_zh,
                "short_zh": short_zh,
                "region": region,
                "share": round(share, 1),
            })

        ranked.sort(key=lambda x: x["share"], reverse=True)
        top5 = ranked[:5]
        top5_sum = sum(x["share"] for x in top5)
        others_share = max(0.0, round(100.0 - top5_sum, 1))
        top1 = ranked[0]
        top3_raw = sum(sorted(provs_raw.values(), reverse=True)[:3])
        top3_share = round(top3_raw if q.get("share_basis") == "national_total" else top3_raw / total * 100.0, 1)
        major_players = sum(1 for x in ranked if x["share"] >= 3.0)

        leader_counts[top1["code"]] = leader_counts.get(top1["code"], 0) + 1

        fields.append({
            "index": spec["index"],
            "slug": slug,
            "name_zh": spec["name_zh"],
            "name_en": spec["name_en"],
            "domain_zh": spec["domain_zh"],
            "accent": spec["accent"],
            "is_gold": spec["is_gold"],
            "image_motif": spec["motif"],
            "image_caption": n.get("image_caption", ""),
            "photo": photos_map.get(slug),
            "pattern_label": q.get("pattern_label", "多省协同发展"),
            "metric_label": q.get("metric_label", "分省统计占比") if q.get("source_ref") else "区域分布估计（分省数据待核验）",
            "source_ref": q.get("source_ref", ""),
            "source_status": q.get("source_status", "sourced") if q.get("source_ref") else "unverified_estimate",
            "metric_scope": q.get("metric_scope"),
            "scope_note": q.get("scope_note"),
            "sample_count": q.get("sample_count"),
            "sample_revenue_cny": q.get("sample_revenue_cny"),
            "sample_manifest": q.get("sample_manifest"),
            "composite_method": q.get("composite_method"),
            "share_basis": q.get("share_basis", "normalized_listed_provinces"),
            "unallocated_share": q.get("unallocated_share", 0),
            "narrative": q.get("narrative", n.get("narrative", "")),
            "milestones": n.get("milestones", [])[:6],
            "chain_summary": q.get("chain_summary", n.get("chain_summary", {})),
            "hubs": h.get("hubs", [])[:8],
            "giants": h.get("giants", [])[:8],
            "provinces": provinces_by_adcode,
            "bins": compute_bins(provs_norm),
            "regions": region_sums,
            "top5": top5,
            "others": {"share": others_share},
            "kpis": {
                "top_prov_code": top1["code"],
                "top_prov_short": top1["short_zh"],
                "top_prov_zh": top1["name_zh"],
                "top_prov_share": top1["share"],
                "scale_kpi": q["scale_kpi"],
                "global_kpi": q["global_kpi"],
                "top3_share": top3_share,
                "major_players": major_players,
            },
        })

    if missing:
        print("ERROR: Missing entries:", missing)
        sys.exit(1)

    leader_summary = []
    for code, cnt in sorted(leader_counts.items(), key=lambda kv: (-kv[1], kv[0])):
        _, name_zh, short_zh, _ = PROVINCE_META[code]
        leader_summary.append({"code": code, "name_zh": name_zh, "short_zh": short_zh, "count": cnt})

    mvp_path = os.path.join(ROOT, "web", "data", "mvp_data.json")
    intro_points = json.load(open(mvp_path, encoding="utf-8")).get("intro_points", []) if os.path.exists(mvp_path) else []

    catalog = [
        {"idx": s["index"], "slug": s["slug"], "zh": s["name_zh"], "sector": s["domain_zh"], "gold": s["is_gold"]}
        for s in INDUSTRIES_60
    ]

    payload = {
        "meta": {
            "title": "中国各产业版图分布图谱",
            "subtitle": "8 大产业板块 × 60 个核心门类 · 区域分工、产业集群与代表企业",
            "window": "2024–2025",
            "total_catalog": len(catalog),
            "live_count": len(fields),
            "sectors": [{"name": s[0], "color": s[1]} for s in SECTORS_60],
            "leader_summary": leader_summary[:8],
        },
        "catalog": catalog,
        "intro_points": intro_points,
        "regional_roles": {
            spec["slug"]: {
                key: narr_all[spec["slug"]]["chain_summary"][key]
                for key in ("row1_label", "row1_items", "row2_label", "row2_items")
            }
            for spec in INDUSTRIES_60
        },
        "pending_quant_review": sorted(allowed_fixes - fixes.keys()),
        "fields": fields,
    }

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"SUCCESS: Built {len(fields)} / 60 industries -> {OUT_PATH}")
    print("Top-1 Province Leaders:", [(x["name_zh"], x["count"]) for x in leader_summary[:10]])


if __name__ == "__main__":
    main()
