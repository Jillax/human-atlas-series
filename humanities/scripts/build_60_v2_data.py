#!/usr/bin/env python3
"""
Synthesize web/data/full_60_v2_data.json (8 domains x 60 civilization pillars)
by mathematically aggregating the verified V2.0 multi-source 96-field dataset
(OpenAlex 1950-2025 + QS 2025 + International Prizes + Soviet calibration + photos)
and overlaying enrich_60v2_patch.json for the 8 newly promoted pillars.
Also updates window.ALL_60_FIELDS in humanities/web/js/iso_map.js.
"""

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from catalog_60_v2 import DOMAIN_COLOR_V2, DOMAINS_V2, FIELDS_60_V2

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
WEB_DIR = ROOT / "web"

COUNTRY_META = {
    "US": ("美国", "北美"), "GB": ("英国", "欧洲"), "FR": ("法国", "欧洲"), "DE": ("德国", "欧洲"),
    "CN": ("中国", "亚洲"), "JP": ("日本", "亚洲"), "IT": ("意大利", "欧洲"), "RU": ("俄罗斯", "欧洲"),
    "SU": ("苏联", "欧洲"), "CA": ("加拿大", "北美"), "AU": ("澳大利亚", "大洋洲"), "CH": ("瑞士", "欧洲"),
    "NL": ("荷兰", "欧洲"), "SE": ("瑞典", "欧洲"), "AT": ("奥地利", "欧洲"), "IN": ("印度", "亚洲"),
    "ES": ("西班牙", "欧洲"), "BR": ("巴西", "南美"), "AR": ("阿根廷", "南美"), "KR": ("韩国", "亚洲"),
    "IL": ("以色列", "亚洲"), "DK": ("丹麦", "欧洲"), "NO": ("挪威", "欧洲"), "BE": ("比利时", "欧洲"),
    "SG": ("新加坡", "亚洲"), "PL": ("波兰", "欧洲"), "GR": ("希腊", "欧洲"), "EG": ("埃及", "非洲"),
    "MX": ("墨西哥", "北美"), "PT": ("葡萄牙", "欧洲"), "IE": ("爱尔兰", "欧洲"), "FI": ("芬兰", "欧洲"),
    "NZ": ("新西兰", "大洋洲"), "ZA": ("南非", "非洲"), "TR": ("土耳其", "亚洲"), "CO": ("哥伦比亚", "南美"),
    "CL": ("智利", "南美"), "PE": ("秘鲁", "南美"), "CZ": ("捷克", "欧洲"), "HU": ("匈牙利", "欧洲"),
    "SI": ("斯洛文尼亚", "欧洲"), "NG": ("尼日利亚", "非洲"), "KE": ("肯尼亚", "非洲"), "IR": ("伊朗", "亚洲"),
    "ID": ("印度尼西亚", "亚洲"), "TW": ("中国台湾", "亚洲"), "HK": ("中国香港", "亚洲"),
}
SMALL_BEACONS = {"NL", "CH", "DK", "IL", "FI", "SE", "NO", "SG", "BE", "AT", "SI"}


def normalize(d: dict[str, float]) -> dict[str, float]:
    clean = {k: max(0.0, float(v)) for k, v in d.items() if float(v) > 0}
    tot = sum(clean.values())
    if tot <= 0:
        return {}
    return {k: (v / tot) * 100.0 for k, v in clean.items()}


def compute_bins(max_pct: float) -> list[list[int]]:
    hi = max(1200, int(round(max_pct * 100)))
    step = max(200, hi // 5)
    return [[100, step], [step, step * 2], [step * 2, step * 3], [step * 3, step * 4], [step * 4, hi + 100]]


def classify_pattern(top5: list[dict]) -> tuple[str, str]:
    extant = [x for x in top5 if x["cc"] != "SU"]
    if not extant:
        return ("多元共生", "multipolar")
    c1, s1 = extant[0]["cc"], extant[0]["share"]
    c2, s2 = (extant[1]["cc"], extant[1]["share"]) if len(extant) > 1 else ("", 0.0)
    s3 = extant[2]["share"] if len(extant) > 2 else 0.0
    top2 = {c1, c2}
    top3 = {x["cc"] for x in extant[:3]}

    if top2 == {"US", "GB"} and (s1 + s2) >= 48.0 and s2 >= 14.0 and s3 < 13.0:
        return ("英美双核", "us-cn")
    if top2 == {"FR", "DE"} and (s1 + s2) >= 40.0:
        return ("法德双核", "us-cn")
    if top2 == {"US", "CN"} and (s1 + s2) >= 46.0 and s2 >= 16.0:
        return ("中美双雄", "us-cn")
    if s1 >= 34.0 and (s1 / max(s2, 0.1)) >= 1.75:
        if c1 == "US":
            return ("美国引领", "us-lead")
        if c1 == "CN":
            return ("中国领跑", "cn-lead")
        if c1 == "FR":
            return ("法国引领", "beacon")
        if c1 == "GB":
            return ("英国引领", "us-lead")
    if top3 & SMALL_BEACONS:
        return ("多极·灯塔", "beacon")
    return ("多元共生", "multipolar")


def main():
    d96 = json.loads((WEB_DIR / "data" / "full_96_data.json").read_text(encoding="utf-8"))
    by_slug = {f["slug"]: f for f in d96["fields"]}

    patch_path = SCRIPTS_DIR / "enrich_60v2_patch.json"
    patch = json.loads(patch_path.read_text(encoding="utf-8")) if patch_path.exists() else {}

    credits_path = WEB_DIR / "data" / "photo_credits.json"
    photo_credits = json.loads(credits_path.read_text(encoding="utf-8")) if credits_path.exists() else {}

    fields_out = []
    top1_counter = Counter()
    pattern_counter = Counter()
    global_total_works = 0
    global_cited15_works = 0

    for cfg in FIELDS_60_V2:
        slug = cfg["slug"]
        src_list = [by_slug[s] for s in cfg["sources"] if s in by_slug]
        assert src_list, f"Missing source for {slug}: {cfg['sources']}"
        primary = src_list[0]

        # Aggregate OpenAlex works & cited15 across merged sources
        total_works = sum(int(x["kpis"].get("total_works", 0)) for x in src_list)
        cited15_works = sum(int(x["kpis"].get("cited15_works", 0)) for x in src_list)
        global_total_works += total_works
        global_cited15_works += cited15_works

        # Weighted aggregation of country shares (primary gets 1.0, secondary merged subfields weighted by sqrt(works))
        cc_acc = defaultdict(float)
        sci_acc = defaultdict(float)
        ind_acc = defaultdict(float)
        has_soviet = False
        soviet_share_acc = 0.0
        total_w = 0.0

        for idx_s, x in enumerate(src_list):
            w = 1.0 if idx_s == 0 else max(0.35, min(0.8, (x["kpis"].get("total_works", 1) / max(1, primary["kpis"].get("total_works", 1))) ** 0.5))
            total_w += w
            for cc, val in (x.get("countries") or {}).items():
                cc_acc[cc] += (val / 100.0) * w
            for item_t in (x.get("science_top3") or []):
                sci_acc[item_t["cc"]] += item_t["share"] * w
            for item_t in (x.get("industry_top3") or []):
                ind_acc[item_t["cc"]] += item_t["share"] * w
            for item_t in (x.get("top5") or []):
                if item_t["cc"] == "SU":
                    has_soviet = True
                    soviet_share_acc += item_t["share"] * w

        comp = normalize(cc_acc)
        # Preserve Soviet Union in top5 if present in merged sources
        comp_with_su = dict(comp)
        if has_soviet and total_w > 0:
            su_sh = soviet_share_acc / total_w
            if su_sh >= 3.0:
                comp_with_su["SU"] = su_sh
                comp_with_su = normalize(comp_with_su)

        comp_sorted = sorted(comp_with_su.items(), key=lambda kv: kv[1], reverse=True)
        top5 = [
            {"cc": cc, "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0], "share": round(sh, 1)}
            for cc, sh in comp_sorted[:5]
        ]
        soviet_in_top5 = any(x["cc"] == "SU" for x in top5)
        others_share = round(max(0.0, 100.0 - sum(x["share"] for x in top5)), 1)

        # Continent breakdown on extant map shares
        cont_acc = defaultdict(float)
        for cc, sh in comp.items():
            cont = COUNTRY_META.get(cc, (cc, "其他"))[1]
            if cont in ("北美", "欧洲", "亚洲", "大洋洲", "南美", "非洲"):
                cont_acc[cont] += sh
        continents_pct = {k: round(v, 1) for k, v in cont_acc.items()}

        # Science (Outputs) & Industry (Impact + Institutions) Top 3 — weighted average, NOT re-normalized to 100%
        science_top3 = [
            {"cc": cc, "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0], "share": round(val / max(total_w, 1e-9), 1)}
            for cc, val in sorted(sci_acc.items(), key=lambda kv: kv[1], reverse=True)[:3]
        ] or primary.get("science_top3", [])
        industry_top3 = [
            {"cc": cc, "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0], "share": round(val / max(total_w, 1e-9), 1)}
            for cc, val in sorted(ind_acc.items(), key=lambda kv: kv[1], reverse=True)[:3]
        ] or primary.get("industry_top3", [])

        pattern_label, pattern_key = classify_pattern(top5)
        top1_cc = top5[0]["cc"]
        top1_zh = top5[0]["name_zh"]
        top1_share = top5[0]["share"]
        top3_share = round(sum(x["share"] for x in top5[:3]), 1)
        major_players = sum(1 for _, sh in comp_sorted if sh >= 2.0)

        top1_counter[top1_cc] += 1
        pattern_counter[pattern_label] += 1

        # Apply patch for the 8 newly promoted pillars; otherwise inherit dense primary content
        p_item = patch.get(slug, {})
        narrative = p_item.get("narrative") or primary.get("narrative", "")
        milestones = p_item.get("milestones") or primary.get("milestones", [])
        science_hubs = p_item.get("science_hubs") or primary.get("science_hubs", [])
        industry_giants = p_item.get("industry_giants") or primary.get("industry_giants", [])
        beacon_titles = p_item.get("beacon_titles") or primary.get("beacon_titles") or ["核心学派与学术重镇", "代表人物与传世名作"]
        reality_kpi = p_item.get("key_stat") or primary["kpis"].get("reality_kpi")

        countries_int = {cc: int(round(sh * 100)) for cc, sh in comp.items() if cc != "SU"}
        max_extant = max(comp.values()) if comp else top1_share

        fields_out.append({
            "index": cfg["index"],
            "slug": slug,
            "name_zh": cfg["name_zh"],
            "name_en": cfg["name_en"],
            "domain_zh": cfg["domain_zh"],
            "accent": DOMAIN_COLOR_V2[cfg["domain_zh"]],
            "is_gold": top1_share >= 42.0,
            "track_type": primary.get("track_type", "dual"),
            "track_label": primary.get("track_label", "双轨均衡型 · 学术研究50% × 建制典范50%"),
            "weights": primary.get("weights", {"science": 50, "industry": 50}),
            "pattern_label": pattern_label,
            "pattern_key": pattern_key,
            "industry_source": primary.get("industry_source", "OpenAlex × QS 2025 × 国际最高荣誉"),
            "wipo_pct": None,
            "science_hubs": science_hubs[:8],
            "industry_giants": industry_giants[:8],
            "beacon_titles": beacon_titles,
            "milestones": milestones[:15],
            "narrative": narrative,
            "photo": photo_credits.get(slug) or primary.get("photo"),
            "image_motif": "neural",
            "image_caption": cfg["name_en"],
            "kpis": {
                "total_works": total_works,
                "cited15_works": cited15_works,
                "country_count": len(countries_int),
                "top_country_cc": top1_cc,
                "top_country_zh": top1_zh,
                "top_country_share": top1_share,
                "top3_share": top3_share,
                "major_players": major_players,
                "wipo_volume": 0,
                "reality_kpi": reality_kpi,
            },
            "countries": countries_int,
            "bins": compute_bins(max_extant),
            "top5": top5,
            "others": {"share": others_share},
            "science_top3": science_top3,
            "industry_top3": industry_top3,
            "continents": continents_pct,
            "has_soviet_in_top5": soviet_in_top5,
        })

    leader_summary = [
        {"cc": cc, "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0], "count": cnt}
        for cc, cnt in top1_counter.most_common()
    ]

    # Compute 60-field cumulative country score ranking (1% share in 1 field = 1 point; total pool = 6,000 pts)
    # Fold HK & MO into CN (中国含港澳) for compliant statistical aggregation.
    score_acc = defaultdict(float)
    rank_top1 = defaultdict(int)
    rank_top3 = defaultdict(int)
    for f in fields_out:
        folded = defaultdict(float)
        for cc, val in (f.get("countries") or {}).items():
            eff_cc = "CN" if cc in ("HK", "MO") else cc
            folded[eff_cc] += val / 100.0
        sorted_f = sorted(folded.items(), key=lambda kv: kv[1], reverse=True)
        for pos, (cc, pts) in enumerate(sorted_f):
            score_acc[cc] += pts
            if pos == 0:
                rank_top1[cc] += 1
            if pos < 3:
                rank_top3[cc] += 1

    country_ranking = []
    for r_idx, (cc, sc) in enumerate(sorted(score_acc.items(), key=lambda kv: kv[1], reverse=True)[:24], 1):
        country_ranking.append({
            "rank": r_idx,
            "cc": cc,
            "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0],
            "score": round(sc, 1),
            "avg_share": round(sc / len(fields_out), 2),
            "top1_count": rank_top1[cc],
            "top3_count": rank_top3[cc],
        })

    out_payload = {
        "meta": {
            "window": "1950–2026",
            "methodology": "V4.0 REF × ENRESSH 三支柱四档量化：8 大板块 × 60 领域（OpenAlex CWTS四重去水 × SCImago/Scopus 双库交叉 + 15项国际大奖与14项现实官方年报 + 三源综合学科建制 + 苏联历史校准）",
            "global_total_works": global_cited15_works,
            "global_raw_works": global_total_works,
            "domains": [{"name_zh": n, "color": c} for n, c in DOMAINS_V2],
            "leader_summary": leader_summary,
            "pattern_summary": dict(pattern_counter),
            "country_ranking": country_ranking,
        },
        "intro_points": d96.get("intro_points", []),
        "fields": fields_out,
    }

    out_json = WEB_DIR / "data" / "full_60_v2_data.json"
    out_json.write_text(json.dumps(out_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    # Update window.ALL_60_FIELDS in humanities/web/js/iso_map.js
    iso_js_path = WEB_DIR / "js" / "iso_map.js"
    iso_text = iso_js_path.read_text(encoding="utf-8")
    all60_js = json.dumps(
        [{"idx": f["index"], "zh": f["name_zh"], "gold": f["is_gold"]} for f in fields_out],
        ensure_ascii=False,
    )
    iso_text = re.sub(
        r"window\.ALL_60_FIELDS\s*=\s*\[[\s\S]*?\];",
        f"window.ALL_60_FIELDS = {all60_js};",
        iso_text,
    )
    iso_js_path.write_text(iso_text, encoding="utf-8")

    ms_min = min(len(f["milestones"]) for f in fields_out)
    hub_min = min(len(f["science_hubs"]) for f in fields_out)
    gi_min = min(len(f["industry_giants"]) for f in fields_out)
    photos_ok = sum(1 for f in fields_out if f.get("photo") and (WEB_DIR / f["photo"]["file"].lstrip("./")).exists())
    print(f"Built {out_json.name}: {len(fields_out)} fields | total_works={global_total_works:,}")
    print(f"Density: min_ms={ms_min}, min_hubs={hub_min}, min_giants={gi_min}, photos={photos_ok}/60")
    print("Top-1:", leader_summary)
    print("Patterns:", dict(pattern_counter))


if __name__ == "__main__":
    main()
