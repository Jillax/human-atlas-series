#!/usr/bin/env python3
"""
Synthesize web/data/full_72_data.json (8 domains x 9 civilization pillars = 72 fields)
by aggregating verified multi-source 96-field data + enrich_60v2_patch.json +
enrich_72_new12.json + photo_credits.json.
Computes 7,200-point Top 24 country score ranking (1% = 1 pt, 中国含港澳)
and updates window.ALL_60_FIELDS in humanities/web/js/iso_map.js.
"""

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from catalog_72 import DOMAIN_COLOR_72, DOMAINS_72, FIELDS_72
from build_humanities_data import (
    CONTINENT_BY_CC,
    PROFILE_META,
    SIX_CONTINENTS,
    _round_continent_shares,
    load_openalex_track,
    load_openalex_top1pct,
)
from canon_prizes_2026 import compute_canon_shares, get_field_external_tags
from qs_subject_rankings_2025 import compute_institution_shares
from scimago_scopus_2024 import compute_scimago_shares

NEW12_PROFILES = {
    "postmodern-french-theory": "humanities",
    "marxist-critical-philosophy": "humanities",
    "eco-philosophy-anthropocene": "humanities",
    "political-economy-inequality": "social_basic",
    "strategic-peace-studies": "social_applied",
    "feminism-gender-theory": "humanities",
    "welfare-state-social-policy": "social_applied",
    "postcolonial-global-south": "humanities",
    "psychoanalysis-depth-psych": "humanities",
    "mythology-folklore-oral": "humanities",
    "photography-documentary": "arts",
    "game-studies-interactive-art": "arts",
}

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
    "ID": ("印度尼西亚", "亚洲"), "TW": ("中国台湾", "亚洲"), "HK": ("中国香港", "亚洲"), "MO": ("中国澳门", "亚洲"),
}
SMALL_BEACONS = {"NL", "CH", "DK", "IL", "FI", "SE", "NO", "SG", "BE", "AT", "SI"}


def normalize(d: dict[str, float]) -> dict[str, float]:
    clean = {k.upper(): max(0.0, float(v)) for k, v in (d or {}).items() if float(v) > 0}
    tot = sum(clean.values())
    return {k: (v / tot) * 100.0 for k, v in clean.items()} if tot > 0 else {}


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

    patch_v2 = json.loads((SCRIPTS_DIR / "enrich_60v2_patch.json").read_text(encoding="utf-8"))
    new12 = json.loads((SCRIPTS_DIR / "enrich_72_new12.json").read_text(encoding="utf-8"))
    align_overrides = {}
    for af in ("align_new13.json", "align_merged_a.json", "align_merged_b.json", "align_beacons_a.json", "align_beacons_b.json"):
        ap = SCRIPTS_DIR / af
        if ap.exists():
            for k, v in json.loads(ap.read_text(encoding="utf-8")).items():
                align_overrides.setdefault(k, {}).update(v)
    expand_beacons = {}
    for ef in ("expand_beacons_part1.json", "expand_beacons_part2.json", "expand_beacons_part3.json"):
        ep = SCRIPTS_DIR / ef
        if ep.exists():
            expand_beacons.update(json.loads(ep.read_text(encoding="utf-8")))
    photo_credits = json.loads((WEB_DIR / "data" / "photo_credits.json").read_text(encoding="utf-8"))

    fields_out = []
    top1_counter = Counter()
    pattern_counter = Counter()
    global_cited15 = 0
    global_raw = 0

    for cfg in FIELDS_72:
        slug = cfg["slug"]
        src_list = [by_slug[s] for s in cfg.get("sources", []) if s in by_slug]
        n12 = new12.get(slug) if cfg.get("is_new12") else None
        p_item = n12 or patch_v2.get(slug) or {}

        if cfg.get("is_new12") and slug in NEW12_PROFILES:
            # 100% Pure External Objective V4.0 computation for the 12 standalone 72-scheme pillars
            profile = NEW12_PROFILES[slug]
            w_research, w_honors, w_qs, sub_a_weights, track_label = PROFILE_META[profile]
            w_canon_inst = w_honors + w_qs

            total_works, cited15_works, oa_track = load_openalex_track(slug, None, None, sub_a_weights)
            sep_path = WEB_DIR / "data" / "cache_sep_canon.json"
            SEP_PRIMARY_12 = {"postmodern-french-theory", "marxist-critical-philosophy"}
            SEP_PHIL_12 = SEP_PRIMARY_12 | {"eco-philosophy-anthropocene"}
            sep_sh = {}
            if slug in SEP_PHIL_12 and sep_path.exists():
                _sep_all = json.loads(sep_path.read_text(encoding="utf-8"))
                sep_sh = normalize((_sep_all.get(slug) or {}).get("shares") or {})

            if sep_sh and oa_track:
                w_sep = 0.60 if slug in SEP_PRIMARY_12 else 0.35
                a_ccs = set(oa_track) | set(sep_sh)
                track_a = normalize({cc: (1.0 - w_sep) * oa_track.get(cc, 0.0) + w_sep * sep_sh.get(cc, 0.0) for cc in a_ccs})
            elif profile in ("humanities", "arts"):
                track_a = oa_track
            else:
                scimago_sh = normalize(compute_scimago_shares(slug, cfg.get("domain_zh", "")))
                if scimago_sh and oa_track:
                    w_scimago = 0.20 if profile == "social_basic" else 0.30
                    w_oa = 1.0 - w_scimago
                    a_ccs = set(oa_track) | set(scimago_sh)
                    track_a = normalize({cc: w_oa * oa_track.get(cc, 0.0) + w_scimago * scimago_sh.get(cc, 0.0) for cc in a_ccs})
                else:
                    track_a = oa_track

            top1pct_sh = sep_sh or load_openalex_top1pct(slug, None) or track_a
            inst_sh = normalize(compute_institution_shares(slug))
            canon_sh = normalize(compute_canon_shares(slug, {}, top1pct_sh))
            b_ccs = set(inst_sh) | set(canon_sh)
            w_inst_rel = w_qs / max(w_canon_inst, 1e-9)
            w_hon_rel = w_honors / max(w_canon_inst, 1e-9)
            track_b = normalize({cc: w_inst_rel * inst_sh.get(cc, 0.0) + w_hon_rel * canon_sh.get(cc, 0.0) for cc in b_ccs})

            all_ccs = set(track_a) | set(track_b)
            comp_with_su = normalize({cc: w_research * track_a.get(cc, 0.0) + w_canon_inst * track_b.get(cc, 0.0) for cc in all_ccs})
            comp = normalize({cc: v for cc, v in comp_with_su.items() if cc != "SU"})
            science_top3 = [{"cc": cc, "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0], "share": round(sh, 1)} for cc, sh in sorted(track_a.items(), key=lambda kv: kv[1], reverse=True)[:3]]
            industry_top3 = [{"cc": cc, "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0], "share": round(sh, 1)} for cc, sh in sorted(track_b.items(), key=lambda kv: kv[1], reverse=True)[:3]]
            ext_tags = get_field_external_tags(slug)
            ext_note = " / ".join(ext_tags) if ext_tags else "OpenAlex Top 1% 学术经典"
            track_type = "dual"
            industry_source = f"学术著述(OA+Scopus) {int(round(w_research*100))}% · 综合影响({ext_note}) {int(round(w_honors*100))}% · 学科建制 {int(round(w_qs*100))}%"
            weights = {"science": int(round(w_research * 100)), "industry": int(round(w_canon_inst * 100))}
            photo_meta = photo_credits.get(slug) or (src_list[0].get("photo") if src_list else None)
            primary = src_list[0] if src_list else {}
        elif src_list:
            primary = src_list[0]
            total_works = sum(int(x["kpis"].get("total_works", 0)) for x in src_list)
            cited15_works = sum(int(x["kpis"].get("cited15_works", 0)) for x in src_list)
            cc_acc = defaultdict(float)
            sci_acc = defaultdict(float)
            ind_acc = defaultdict(float)
            has_su = False
            su_acc = 0.0
            tw = 0.0
            for idx_s, x in enumerate(src_list):
                w = 1.0 if idx_s == 0 else max(0.35, min(0.8, (x["kpis"].get("total_works", 1) / max(1, primary["kpis"].get("total_works", 1))) ** 0.5))
                tw += w
                for cc, val in (x.get("countries") or {}).items():
                    cc_acc[cc] += (val / 100.0) * w
                for it in (x.get("science_top3") or []):
                    sci_acc[it["cc"]] += it["share"] * w
                for it in (x.get("industry_top3") or []):
                    ind_acc[it["cc"]] += it["share"] * w
                for it in (x.get("top5") or []):
                    if it["cc"] == "SU":
                        has_su = True
                        su_acc += it["share"] * w
            comp = normalize(cc_acc)
            comp_with_su = dict(comp)
            if has_su and tw > 0 and (su_acc / tw) >= 3.0:
                comp_with_su["SU"] = su_acc / tw
                comp_with_su = normalize(comp_with_su)
            science_top3 = [{"cc": cc, "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0], "share": round(val / max(tw, 1e-9), 1)} for cc, val in sorted(sci_acc.items(), key=lambda kv: kv[1], reverse=True)[:3]] or primary.get("science_top3", [])
            industry_top3 = [{"cc": cc, "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0], "share": round(val / max(tw, 1e-9), 1)} for cc, val in sorted(ind_acc.items(), key=lambda kv: kv[1], reverse=True)[:3]] or primary.get("industry_top3", [])

            track_type = primary.get("track_type", "dual")
            track_label = primary.get("track_label", "基础社科型 · 学术著述45% × 综合影响43% × 学科建制12%")
            industry_source = primary.get("industry_source", "OpenAlex × Scopus × 国际大奖与官方年报")
            weights = primary.get("weights", {"science": 50, "industry": 50})
            photo_meta = photo_credits.get(slug) or primary.get("photo")
        else:
            raise ValueError(f"Unmapped 72-scheme field: {slug}")

        global_cited15 += cited15_works
        global_raw += total_works

        comp_sorted = sorted(comp_with_su.items(), key=lambda kv: kv[1], reverse=True)
        top5 = [{"cc": cc, "name_zh": COUNTRY_META.get(cc, (cc, "其他"))[0], "share": round(sh, 1)} for cc, sh in comp_sorted[:5]]
        soviet_in_top5 = any(x["cc"] == "SU" for x in top5)
        others_share = round(max(0.0, 100.0 - sum(x["share"] for x in top5)), 1)

        cont_acc = defaultdict(float)
        for cc, sh in comp.items():
            cont = CONTINENT_BY_CC.get(cc) or COUNTRY_META.get(cc, (cc, "其他"))[1]
            if cont in SIX_CONTINENTS:
                cont_acc[cont] += sh
        continents_pct = _round_continent_shares(cont_acc)

        pattern_label, pattern_key = classify_pattern(top5)
        top1_cc, top1_zh, top1_share = top5[0]["cc"], top5[0]["name_zh"], top5[0]["share"]
        top3_share = round(sum(x["share"] for x in top5[:3]), 1)
        major_players = sum(1 for _, sh in comp_sorted if sh >= 2.0)

        top1_counter[top1_cc] += 1
        pattern_counter[pattern_label] += 1

        ov = align_overrides.get(slug, {})
        narrative = ov.get("narrative") or p_item.get("narrative") or primary.get("narrative", "")
        milestones = (ov.get("milestones") or p_item.get("milestones") or primary.get("milestones", []))[:15]
        eb = expand_beacons.get(slug, {})
        base_hubs = list(ov.get("science_hubs") or p_item.get("science_hubs") or primary.get("science_hubs", []))[:8]
        for h in eb.get("extra_hubs") or []:
            if h not in base_hubs and len(base_hubs) < 10:
                base_hubs.append(h)
        science_hubs = base_hubs[:10]
        base_giants = list(ov.get("industry_giants") or p_item.get("industry_giants") or primary.get("industry_giants", []))[:8]
        for g in eb.get("extra_giants") or []:
            if g not in base_giants and len(base_giants) < 10:
                base_giants.append(g)
        industry_giants = base_giants[:10]
        beacon_titles = ov.get("beacon_titles") or p_item.get("beacon_titles") or primary.get("beacon_titles") or ["核心学派与学术重镇", "代表人物与传世名作"]
        reality_kpi = p_item.get("key_stat") or (primary.get("kpis") or {}).get("reality_kpi")

        countries_int = {cc: int(round(sh * 100)) for cc, sh in comp.items() if cc != "SU"}
        max_extant = max(comp.values()) if comp else top1_share

        fields_out.append({
            "index": cfg["index"],
            "slug": slug,
            "name_zh": cfg["name_zh"],
            "name_en": cfg["name_en"],
            "domain_zh": cfg["domain_zh"],
            "accent": DOMAIN_COLOR_72[cfg["domain_zh"]],
            "is_gold": top1_share >= 42.0,
            "track_type": track_type,
            "track_label": track_label,
            "weights": weights,
            "pattern_label": pattern_label,
            "pattern_key": pattern_key,
            "industry_source": industry_source,
            "wipo_pct": None,
            "science_hubs": science_hubs,
            "industry_giants": industry_giants,
            "beacon_titles": beacon_titles,
            "milestones": milestones,
            "narrative": narrative,
            "photo": photo_meta,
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

    # 72-field cumulative country score ranking (1% = 1 pt; total pool = 7,200 pts; 中国含港澳)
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
            "methodology": "V3.0 终极版：8 大文明板块 × 9 项 = 72 关键领域（OpenAlex 被引≥15高门槛 + QS 2025 + 国际顶级奖项 + 苏联历史校准）",
            "global_total_works": global_cited15,
            "global_raw_works": global_raw,
            "domains": [{"name_zh": n, "color": c} for n, c in DOMAINS_72],
            "leader_summary": leader_summary,
            "pattern_summary": dict(pattern_counter),
            "country_ranking": country_ranking,
        },
        "intro_points": d96.get("intro_points", []),
        "fields": fields_out,
    }

    out_json = WEB_DIR / "data" / "full_72_data.json"
    out_json.write_text(json.dumps(out_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    # Update window.ALL_60_FIELDS in humanities/web/js/iso_map.js to all 72 fields
    iso_js_path = WEB_DIR / "js" / "iso_map.js"
    iso_text = iso_js_path.read_text(encoding="utf-8")
    all72_js = json.dumps(
        [{"idx": f["index"], "zh": f["name_zh"], "gold": f["is_gold"]} for f in fields_out],
        ensure_ascii=False,
    )
    iso_text = re.sub(
        r"window\.ALL_60_FIELDS\s*=\s*\[[\s\S]*?\];",
        f"window.ALL_60_FIELDS = {all72_js};",
        iso_text,
    )
    iso_js_path.write_text(iso_text, encoding="utf-8")

    ms_min = min(len(f["milestones"]) for f in fields_out)
    hub_min = min(len(f["science_hubs"]) for f in fields_out)
    gi_min = min(len(f["industry_giants"]) for f in fields_out)
    photos_ok = sum(1 for f in fields_out if f.get("photo") and (WEB_DIR / f["photo"]["file"].lstrip("./")).exists())
    print(f"Built {out_json.name}: {len(fields_out)} fields | cited15_total={global_cited15:,}")
    print(f"Density: min_ms={ms_min}, min_hubs={hub_min}, min_giants={gi_min}, photos={photos_ok}/72")
    print("Top-1:", leader_summary)
    print("Top-5 Ranking:", [(r["rank"], r["name_zh"], r["score"]) for r in country_ranking[:5]])


if __name__ == "__main__":
    main()
