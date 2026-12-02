#!/usr/bin/env python3
"""
100% Objective Primary Canon Citation-Weighted Track (V4.1)
Uses OpenAlex Top-200 most-cited works (clean philosophy filters) + Batch Wikidata SPARQL
(P108 employer institution country majority vote, tie-broken by P27 citizenship; fallback
OpenAlex affiliations majority-year count). Never uses buggy last_known_institutions.
"""

import json
import math
import os
import re
import time
from collections import Counter, defaultdict
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "web" / "data"
AUTHOR_CACHE_PATH = DATA_DIR / "cache_author_countries.json"
CANON_CACHE_PATH = DATA_DIR / "cache_canon_top200.json"

API_KEY = os.environ.get("OPENALEX_API_KEY", "").strip()
PROXIES = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}
HEADERS = {"User-Agent": "HumanitiesAtlas/4.1 (mailto:research@example.org)"}

TARGET_FIELDS = {
    "continental-philosophy": {
        "filter": "publication_year:1945-2025,primary_topic.id:T12366|T13497,type:book|book-chapter|article,is_paratext:false,is_retracted:false",
        "exclude_title_re": r"(?i)\b(nursing|qualitative research|phenomenograph|lived experience|ipa|clinical|patient|health care|pedagog)",
    },
    "postmodern-french-theory": {
        "filter": "publication_year:1945-2025,primary_topic.id:T12295|T12942|T12559,type:book|book-chapter|article,is_paratext:false,is_retracted:false",
        "exclude_title_re": r"(?i)\b(nursing|clinical|patient|pedagog)",
    },
    "marxist-critical-philosophy": {
        "filter": "publication_year:1945-2025,primary_topic.id:T14278|T12397|T11743,type:book|book-chapter|article,is_paratext:false,is_retracted:false",
        "exclude_title_re": r"(?i)\b(nursing|clinical|patient)",
    },
    "east-asian-philosophy": {
        "filter": "publication_year:1945-2025,primary_topic.id:T10893,type:book|book-chapter|article,is_paratext:false,is_retracted:false",
        "exclude_title_re": r"(?i)\b(nursing|clinical|patient)",
    },
}


def make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update(HEADERS)
    s.proxies = PROXIES
    return s


def norm_name(name: str) -> str:
    return (name or "").replace("\u2010", "-").replace("\u2011", "-").replace("\u2013", "-").strip()


def batch_resolve_wikidata_sparql(s: requests.Session, names: list[str]) -> dict[str, str]:
    """Batch-resolve author names via Wikidata SPARQL (P108 employer country majority vote, tie-break P27)."""
    resolved = {}
    clean_names = []
    variants_map = defaultdict(list)
    for raw in names:
        n = norm_name(raw)
        if not n or len(n) < 3:
            continue
        clean_names.append(n)
        variants_map[n].append(raw)
        # Also try hyphenated/unhyphenated or without middle initial (e.g. "Hans Georg Gadamer" -> "Hans-Georg Gadamer", "Paul Ricœur" -> "Paul Ricoeur")
        if "Hans Georg" in n:
            v = n.replace("Hans Georg", "Hans-Georg")
            clean_names.append(v); variants_map[v].append(raw)
        # Strip single-letter middle initial like "David L. Hall" -> "David Hall"
        no_mid = re.sub(r"\s+[A-Z]\.\s+", " ", n)
        if no_mid != n:
            clean_names.append(no_mid); variants_map[no_mid].append(raw)

    uniq = sorted(set(clean_names))
    emp_counts = defaultdict(Counter)
    cit_sets = defaultdict(set)

    for i in range(0, len(uniq), 25):
        chunk = uniq[i:i + 25]
        vals = " ".join('"' + x.replace('"', '') + '"@en' for x in chunk)
        q = f"""
        SELECT ?name ?kind ?cc WHERE {{
          VALUES ?name {{ {vals} }}
          ?item rdfs:label ?name .
          ?item wdt:P31 wd:Q5 .
          {{
            ?item wdt:P108/wdt:P17/wdt:P297 ?cc .
            BIND("emp" AS ?kind)
          }} UNION {{
            ?item wdt:P27/wdt:P297 ?cc .
            BIND("cit" AS ?kind)
          }}
        }}
        """
        for attempt in range(2):
            try:
                r = s.post(
                    "https://query.wikidata.org/sparql",
                    data={"query": q},
                    headers={"Accept": "application/sparql-results+json"},
                    timeout=18,
                )
                if r.status_code == 200:
                    for b in r.json().get("results", {}).get("bindings", []):
                        nm = b["name"]["value"]
                        cc = b["cc"]["value"].upper()
                        if cc == "UK": cc = "GB"
                        if cc in ("HK", "TW", "MO"): cc = "CN"
                        if b["kind"]["value"] == "emp":
                            emp_counts[nm][cc] += 1
                        else:
                            cit_sets[nm].add(cc)
                    break
                time.sleep(1.0)
            except Exception:
                time.sleep(1.0)

    for nm, raws in variants_map.items():
        ec = emp_counts.get(nm)
        cs = cit_sets.get(nm, set())
        cc = ""
        if ec:
            # Prefer employer country with highest institution count; tie-break by citizenship match
            ranked = sorted(ec.items(), key=lambda kv: (kv[1], 1 if kv[0] in cs else 0), reverse=True)
            cc = ranked[0][0]
        elif cs:
            cc = sorted(cs)[0]
        if cc:
            for raw in raws:
                if raw not in resolved:
                    resolved[raw] = cc
    return resolved


def fetch_top200_for_field(slug: str, cfg: dict, author_cache: dict[str, dict]) -> dict:
    s = make_session()
    r = {}
    for attempt in range(4):
        try:
            resp = s.get(
                "https://api.openalex.org/works",
                params={
                    "filter": cfg["filter"],
                    "sort": "cited_by_count:desc",
                    "per-page": 200,
                    "select": "id,publication_year,title,cited_by_count,language,type,authorships",
                    "api_key": API_KEY,
                },
                timeout=30,
            )
            if resp.status_code == 200:
                r = resp.json()
                break
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    works = r.get("results", [])
    excl_re = re.compile(cfg["exclude_title_re"]) if cfg.get("exclude_title_re") else None

    clean_works = []
    for w in works:
        title = w.get("title") or ""
        if excl_re and excl_re.search(title):
            continue
        auths = w.get("authorships") or []
        if not auths:
            continue
        a0 = auths[0]
        aid = ((a0.get("author") or {}).get("id") or "").split("/")[-1]
        aname = ((a0.get("author") or {}).get("display_name") or "").strip()
        if not aid and aname:
            aid = f"name:{aname}"
        work_ccs = [c.upper() for c in (a0.get("countries") or []) if len(c) == 2]
        work_ccs = ["GB" if c == "UK" else ("CN" if c in ("HK", "TW", "MO") else c) for c in work_ccs]
        clean_works.append({
            "id": w["id"].split("/")[-1],
            "year": w.get("publication_year"),
            "title": title,
            "cited_by_count": int(w.get("cited_by_count") or 0),
            "type": w.get("type"),
            "lang": w.get("language"),
            "aid": aid,
            "aname": aname,
            "work_cc": work_ccs[0] if work_ccs else "",
        })

    # 1. Batch Wikidata SPARQL resolution for all primary authors
    aid_to_name = {}
    for w in clean_works:
        if w["aid"] and w["aname"]:
            aid_to_name[w["aid"]] = w["aname"]
    need_wd_aids = [aid for aid in aid_to_name if (author_cache.get(aid) or {}).get("source") != "wikidata_sparql"]
    if need_wd_aids:
        wd_map = batch_resolve_wikidata_sparql(s, [aid_to_name[a] for a in need_wd_aids])
        for aid in need_wd_aids:
            nm = aid_to_name[aid]
            if nm in wd_map:
                author_cache[aid] = {"name": nm, "cc": wd_map[nm], "source": "wikidata_sparql"}

    # 2. Fallback to OpenAlex Author affiliations (majority-year weighted, NEVER last_known_institutions)
    need_oa = [aid for aid in aid_to_name if aid.startswith("A") and not (author_cache.get(aid) or {}).get("cc")]
    for i in range(0, len(need_oa), 50):
        chunk = need_oa[i:i + 50]
        try:
            ra = s.get(
                "https://api.openalex.org/authors",
                params={"filter": "ids.openalex:" + "|".join(chunk), "select": "id,display_name,affiliations", "per-page": 50, "api_key": API_KEY},
                timeout=25,
            ).json()
            for a in ra.get("results", []):
                aid = a["id"].split("/")[-1]
                cc_score = defaultdict(int)
                for af in (a.get("affiliations") or []):
                    icc = (af.get("institution") or {}).get("country_code")
                    if icc:
                        icc = "GB" if icc.upper() == "UK" else ("CN" if icc.upper() in ("HK", "TW", "MO") else icc.upper())
                        cc_score[icc] += max(1, len(af.get("years") or []))
                cc = max(cc_score.items(), key=lambda x: x[1])[0] if cc_score else ""
                author_cache[aid] = {"name": a.get("display_name", ""), "cc": cc, "source": "openalex_aff_years" if cc else "unresolved"}
        except Exception:
            pass

    # Aggregate sqrt(cited_by_count)
    cc_scores = defaultdict(float)
    resolved_cnt = 0
    sample_top15 = []
    for w in clean_works:
        aid_info = author_cache.get(w["aid"], {})
        cc = aid_info.get("cc") or w["work_cc"] or ""
        wt = math.sqrt(max(1, w["cited_by_count"]))
        if cc and len(cc) == 2:
            cc_scores[cc] += wt
            resolved_cnt += 1
        if len(sample_top15) < 15:
            sample_top15.append({
                "year": w["year"],
                "author": w["aname"],
                "cc": cc or "?",
                "source": aid_info.get("source", "work_cc"),
                "cited_by_count": w["cited_by_count"],
                "title": w["title"][:55],
            })

    tot = sum(cc_scores.values()) or 1.0
    shares = {cc: round(val / tot * 100.0, 2) for cc, val in sorted(cc_scores.items(), key=lambda x: x[1], reverse=True)}
    return {
        "slug": slug,
        "total_works_considered": len(clean_works),
        "resolved_works": resolved_cnt,
        "shares": shares,
        "top15_works": sample_top15,
    }


def main():
    if not API_KEY:
        raise SystemExit("ERROR: OPENALEX_API_KEY not set")
    author_cache = json.loads(AUTHOR_CACHE_PATH.read_text(encoding="utf-8")) if AUTHOR_CACHE_PATH.exists() else {}
    out_all = {}

    for slug, cfg in TARGET_FIELDS.items():
        res = fetch_top200_for_field(slug, cfg, author_cache)
        out_all[slug] = res
        top6 = list(res["shares"].items())[:6]
        print(f"\n=== {slug} (resolved {res['resolved_works']}/{res['total_works_considered']}) ===", flush=True)
        print("  sqrt(cit) Top 6:", top6, flush=True)
        for item in res["top15_works"][:10]:
            print(f"    {item['year']} | cit={item['cited_by_count']:>5} | {item['cc']:2s} ({item['source'][:6]:6s}) | {item['author']:22s} | {item['title'][:40]}", flush=True)

    AUTHOR_CACHE_PATH.write_text(json.dumps(author_cache, ensure_ascii=False, indent=2), encoding="utf-8")
    CANON_CACHE_PATH.write_text(json.dumps(out_all, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved {CANON_CACHE_PATH} ({len(author_cache)} authors cached)", flush=True)


if __name__ == "__main__":
    main()
