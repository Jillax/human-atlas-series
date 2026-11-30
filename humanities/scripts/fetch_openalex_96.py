#!/usr/bin/env python3
"""
Track A for the 36 fields added in catalog_96.py.

1. Discover OpenAlex topics from each field's openalex_queries.
2. Keep only Arts & Humanities / Business / Economics / Decision Sciences /
   Psychology / Social Sciences. computational-corpus-linguistics may also
   keep Computer Science topics whose names are NLP or corpus linguistics.
3. Fetch 1950-2025 high-impact works (cited_by_count > 15; article, book,
   book-chapter) by institution country, plus three era slices.

Writes:
  scripts/openalex_topics_96.json
  web/data/cache_96_new/<slug>.json
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

from catalog_96 import NEW_36_FIELDS

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
CACHE_DIR = ROOT / "web" / "data" / "cache_96_new"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

API_KEY = os.environ.get("OPENALEX_API_KEY", "").strip()
PROXY = os.environ.get("OPENALEX_PROXY", "http://127.0.0.1:7897")
HEADERS = {"User-Agent": "HumanitiesAtlas/96 (mailto:research@example.org)"}

ALLOWED_FIELD_IDS = {"12", "14", "20", "32", "33", "18"}
CS_FIELD = "17"
NLP_NAME = re.compile(
    r"linguist|natural language|corpus|computational text|\bnlp\b|language model|parsing|speech",
    re.I,
)
NOISE_NAME = re.compile(
    r"oncolog|epidemi|surgery|clinical trial|protein|quantum|semiconductor|"
    r"computer vision|robotic|photovoltaic|vaccine|cardiolog|neurosurg",
    re.I,
)
TOKEN_RE = re.compile(r"[a-z]{4,}")
STOP = {
    "with", "from", "that", "this", "studies", "study", "theory", "research",
    "modern", "science", "social", "history", "human", "global", "world",
    "analysis", "systems", "system", "based", "using", "their", "into",
}

ERAS = (
    ("1950-1979", "1950-1979"),
    ("1980-2004", "1980-2004"),
    ("2005-2025", "2005-2025"),
)

# Second-pass topics. Field 17 is allowed only for computational-corpus-linguistics.
TOPIC_OVERRIDES: dict[str, list[dict]] = {
    "formal-logic": [
        {"id": "T13558", "name": "Logic and Philosophy of Science", "field_id": "12", "field_name": "Arts and Humanities"},
    ],
    "cold-war-contemporary-history": [
        {"id": "T14005", "name": "Eastern European Communism and Reforms", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T13556", "name": "Historical Influence and Diplomacy", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T14032", "name": "History and International Relations", "field_id": "33", "field_name": "Social Sciences"},
    ],
    "area-studies-civilizations": [
        {"id": "T12242", "name": "Latin American and Latino Studies", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T13162", "name": "African Studies and Ethnography", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T14141", "name": "Colonial History and Postcolonial Studies", "field_id": "33", "field_name": "Social Sciences"},
    ],
    "comparative-education-policy": [
        {"id": "T11300", "name": "Global Educational Policies and Reforms", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T13387", "name": "Politics, Economics, and Education Policy", "field_id": "20", "field_name": "Economics, Econometrics and Finance"},
        {"id": "T12545", "name": "Global Education and Multiculturalism", "field_id": "33", "field_name": "Social Sciences"},
    ],
    "learning-sciences-edtech": [
        {"id": "T14498", "name": "Educational Technology in Learning", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T12260", "name": "Educational Technology and Pedagogy", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T10162", "name": "Online and Blended Learning", "field_id": "33", "field_name": "Social Sciences"},
    ],
    "strategic-comm-advertising-pr": [
        {"id": "T11121", "name": "Public Relations and Crisis Communication", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T13496", "name": "Advertising and Communication Studies", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T12908", "name": "Media, Gender, and Advertising", "field_id": "33", "field_name": "Social Sciences"},
    ],
    "geopolitics-strategic-studies": [
        {"id": "T13369", "name": "European and Russian Geopolitical Military Strategies", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T12572", "name": "Intelligence, Security, War Strategy", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T13120", "name": "Nuclear Issues and Defense", "field_id": "33", "field_name": "Social Sciences"},
    ],
    "peace-conflict-studies": [
        {"id": "T12263", "name": "Peacebuilding and International Security", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T13620", "name": "Education for Peace and Conflict Resolution", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T11863", "name": "Gender, Security, and Conflict", "field_id": "33", "field_name": "Social Sciences"},
    ],
    "environmental-climate-economics": [
        {"id": "T10471", "name": "Climate Change Policy and Economics", "field_id": "20", "field_name": "Economics, Econometrics and Finance"},
        {"id": "T10841", "name": "Economic and Environmental Valuation", "field_id": "20", "field_name": "Economics, Econometrics and Finance"},
    ],
    "computational-corpus-linguistics": [
        {"id": "T10181", "name": "Natural Language Processing Techniques", "field_id": "17", "field_name": "Computer Science"},
    ],
    "personality-psychometrics": [
        {"id": "T11040", "name": "Personality Traits and Psychology", "field_id": "32", "field_name": "Psychology"},
        {"id": "T12848", "name": "Psychological Testing and Assessment", "field_id": "32", "field_name": "Psychology"},
        {"id": "T10467", "name": "Psychometric Methodologies and Testing", "field_id": "18", "field_name": "Decision Sciences"},
    ],
    "social-policy-welfare-work": [
        {"id": "T10443", "name": "Social Policy and Reform Studies", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T13888", "name": "Social Policies and Family", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T13624", "name": "Social Sciences and Policies", "field_id": "33", "field_name": "Social Sciences"},
    ],
    "human-economic-geography": [
        {"id": "T11014", "name": "Agglomeration and Urban Systems", "field_id": "20", "field_name": "Economics, Econometrics and Finance"},
        {"id": "T12853", "name": "Historical Geography and Geographical Thought", "field_id": "33", "field_name": "Social Sciences"},
    ],
    "migration-mobility-geography": [
        {"id": "T11648", "name": "Diaspora, migration, transnational identity", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T10349", "name": "Migration and Labor Dynamics", "field_id": "33", "field_name": "Social Sciences"},
        {"id": "T11980", "name": "Human Mobility and Location-Based Analysis", "field_id": "33", "field_name": "Social Sciences"},
    ],
    "accounting-corporate-governance": [
        {"id": "T13366", "name": "Accounting Theory and Financial Reporting", "field_id": "14", "field_name": "Business, Management and Accounting"},
        {"id": "T10081", "name": "Auditing, Earnings Management, Governance", "field_id": "14", "field_name": "Business, Management and Accounting"},
        {"id": "T10797", "name": "Accounting and Organizational Management", "field_id": "14", "field_name": "Business, Management and Accounting"},
    ],
}

MIN_CITED = {
    "formal-logic": 2000,
}

# Local-journal self-citation bulge: Indonesia ranks inside the raw top 5
# at cited_by_count:>15. These fields are refetched at >50.
STRICT_CITE = {
    "marketing-consumer-behavior": 100,
    "accounting-corporate-governance": 50,
    "area-studies-civilizations": 50,
    "civil-commercial-corporate-law": 50,
    "constitutional-admin-law": 50,
    "organizational-behavior-theory": 50,
    "visual-design-photo-fashion": 50,
    "strategic-comm-advertising-pr": 50,
}


def make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update(HEADERS)
    if PROXY:
        s.proxies = {"http": PROXY, "https": PROXY}
    return s


def tokens(text: str) -> set[str]:
    return {t for t in TOKEN_RE.findall(text.lower()) if t not in STOP}


def country_rows(groups: list[dict]) -> list[dict]:
    rows = []
    for g in groups or []:
        k = (g.get("key") or "").split("/")[-1].upper()
        cnt = int(g.get("count") or 0)
        if k == "UK":
            k = "GB"
        if len(k) == 2 and k.isalpha() and cnt > 0:
            rows.append({"cc": k, "count": cnt})
    rows.sort(key=lambda r: r["count"], reverse=True)
    return rows


def select_topics(field: dict, seen: dict[str, dict]) -> list[dict]:
    q_tokens = set()
    for q in field["openalex_queries"]:
        q_tokens |= tokens(q)
    ranked = []
    for topic in seen.values():
        name = topic["name"]
        if NOISE_NAME.search(name):
            continue
        fld = topic["field_id"]
        if fld not in ALLOWED_FIELD_IDS:
            if not (field["slug"] == "computational-corpus-linguistics" and fld == CS_FIELD and NLP_NAME.search(name)):
                continue
        overlap = len(tokens(name) & q_tokens)
        if overlap <= 0:
            continue
        ranked.append((overlap, int(topic["works_count"]), topic))
    ranked.sort(key=lambda x: (x[0], x[1]), reverse=True)
    picked = []
    for _ov, _works, topic in ranked:
        if topic["id"] not in {p["id"] for p in picked}:
            picked.append(topic)
        if len(picked) == 3:
            break
    return picked


def discover_one(field: dict) -> tuple[str, list[dict], list[dict]]:
    seen: dict[str, dict] = {}
    s = make_session()
    for q in field["openalex_queries"]:
        try:
            r = s.get(
                "https://api.openalex.org/topics",
                params={"search": q, "per-page": 8, "api_key": API_KEY},
                timeout=20,
            )
            if r.status_code != 200:
                continue
            for t in r.json().get("results", []):
                tid = t["id"].split("/")[-1]
                fld = t.get("field") or {}
                fld_id = (fld.get("id") or "").split("/")[-1]
                if tid not in seen:
                    seen[tid] = {
                        "id": tid,
                        "name": t.get("display_name", ""),
                        "field_id": fld_id,
                        "field_name": fld.get("display_name", ""),
                        "works_count": int(t.get("works_count") or 0),
                        "query": q,
                    }
        except Exception:
            pass
        time.sleep(0.04)
    return field["slug"], select_topics(field, seen), list(seen.values())


def get_json(s: requests.Session, params: dict) -> dict | None:
    for attempt in range(4):
        try:
            r = s.get("https://api.openalex.org/works", params=params, timeout=30)
            if r.status_code == 200:
                return r.json()
            if r.status_code == 429:
                time.sleep(1.6 * (attempt + 1))
            else:
                time.sleep(0.7 * (attempt + 1))
        except Exception:
            time.sleep(1.0 * (attempt + 1))
    return None


def fetch_slice(s: requests.Session, base_filter: str, year: str) -> tuple[int, list[dict]]:
    flt = base_filter.replace("publication_year:1950-2025", f"publication_year:{year}")
    data = get_json(
        s,
        {
            "filter": flt,
            "group_by": "authorships.institutions.country_code",
            "per-page": 100,
            "api_key": API_KEY,
        },
    )
    if not data:
        return 0, []
    total = int((data.get("meta") or {}).get("count") or 0)
    return total, country_rows(data.get("group_by"))


def fetch_one(slug: str, topic_ids: list[str], min_cited: int = 15) -> tuple[str, int, int, str]:
    s = make_session()
    tids = "|".join(topic_ids)
    flt = (
        "publication_year:1950-2025,"
        "type:article|book|book-chapter,"
        "is_retracted:false,"
        f"cited_by_count:>{int(min_cited)},"
        f"topics.id:{tids}"
    )
    total, groups = fetch_slice(s, flt, "1950-2025")
    if total <= 0 and not groups:
        return slug, 0, 0, "FAILED"

    all_data = get_json(
        s,
        {
            "filter": (
                "publication_year:1950-2025,"
                "type:article|book|book-chapter,"
                "is_retracted:false,"
                f"topics.id:{tids}"
            ),
            "per-page": 1,
            "api_key": API_KEY,
        },
    )
    total_all = int((all_data or {}).get("meta", {}).get("count") or total)

    eras = {}
    for key, year in ERAS:
        era_total, era_groups = fetch_slice(s, flt, year)
        eras[key] = {"total_cited15": era_total, "country_groups": era_groups}

    payload = {
        "slug": slug,
        "topic_ids": topic_ids,
        "window": "1950-2025",
        "filter": flt,
        "cite_threshold": int(min_cited),
        "total_all_works": total_all,
        "total_cited15": total,
        "country_groups": groups,
        "eras": eras,
    }
    (CACHE_DIR / f"{slug}.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    gsum = sum(x["count"] for x in groups) or 1
    top3 = ", ".join(f"{x['cc']}:{x['count'] * 100 / gsum:.1f}%" for x in groups[:3])
    return slug, total_all, total, top3


def refetch_overrides() -> None:
    topics_path = SCRIPTS_DIR / "openalex_topics_96.json"
    selected = json.loads(topics_path.read_text(encoding="utf-8")) if topics_path.exists() else {}
    for slug, picks in TOPIC_OVERRIDES.items():
        selected[slug] = picks
    topics_path.write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Refetching {len(TOPIC_OVERRIDES)} corrected fields...", flush=True)
    short = []
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = {
            ex.submit(fetch_one, slug, [p["id"] for p in picks]): slug
            for slug, picks in TOPIC_OVERRIDES.items()
        }
        for fut in as_completed(futs):
            slug = futs[fut]
            _, tot_all, tot_c15, top3 = fut.result()
            floor = MIN_CITED.get(slug, 5000)
            flag = "" if tot_c15 >= floor else "  BELOW"
            if tot_c15 < floor:
                short.append(f"{slug} ({tot_c15}<{floor})")
            print(f"{slug:36s} | all={tot_all:>9,} | c>15={tot_c15:>7,} | {top3}{flag}", flush=True)
    if short:
        print("Still below floor:", ", ".join(short))
    else:
        print("All refetched fields meet the cited>15 floor.")


def refetch_strict() -> None:
    topics_path = SCRIPTS_DIR / "openalex_topics_96.json"
    selected = json.loads(topics_path.read_text(encoding="utf-8")) if topics_path.exists() else {}
    for slug, picks in TOPIC_OVERRIDES.items():
        if slug in STRICT_CITE:
            selected[slug] = picks
    topics_path.write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Refetching {len(STRICT_CITE)} fields at a higher citation floor...", flush=True)
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = {}
        for slug, min_cited in STRICT_CITE.items():
            picks = selected.get(slug) or []
            futs[ex.submit(fetch_one, slug, [p["id"] for p in picks], min_cited)] = slug
        for fut in as_completed(futs):
            slug = futs[fut]
            _, tot_all, tot_c15, top3 = fut.result()
            print(
                f"{slug:36s} | c>{STRICT_CITE[slug]:<2}={tot_c15:>7,} | all={tot_all:>9,} | {top3}",
                flush=True,
            )


def main() -> None:
    if "--strict" in sys.argv:
        refetch_strict()
        return
    if "--refetch" in sys.argv:
        refetch_overrides()
        return
    print(f"Discovering topics for {len(NEW_36_FIELDS)} new fields...", flush=True)
    discovered: dict[str, list[dict]] = {}
    candidates_all: dict[str, list[dict]] = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(discover_one, field) for field in NEW_36_FIELDS]
        for fut in as_completed(futs):
            slug, picked, raw = fut.result()
            discovered[slug] = picked
            candidates_all[slug] = sorted(raw, key=lambda x: x["works_count"], reverse=True)[:8]

    selected: dict[str, list[dict]] = {}
    for field in NEW_36_FIELDS:
        slug = field["slug"]
        if slug in TOPIC_OVERRIDES:
            selected[slug] = TOPIC_OVERRIDES[slug]
        else:
            selected[slug] = discovered.get(slug, [])

    topics_path = SCRIPTS_DIR / "openalex_topics_96.json"
    topics_path.write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding="utf-8")
    (SCRIPTS_DIR / "openalex_topics_96_candidates.json").write_text(
        json.dumps(candidates_all, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    empty = [f["slug"] for f in NEW_36_FIELDS if not selected.get(f["slug"])]
    print(f"Topics selected for {36 - len(empty)}/36 | empty={empty}", flush=True)
    for field in NEW_36_FIELDS:
        picks = selected[field["slug"]]
        brief = ", ".join(f"{p['id']}:{p['name'][:42]}" for p in picks)
        print(f"  {field['index']} {field['slug']}: {brief}", flush=True)

    print("\nFetching country distributions...", flush=True)
    tasks = [(field["index"], field["slug"], [p["id"] for p in selected[field["slug"]]]) for field in NEW_36_FIELDS]
    results = {}
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = {
            ex.submit(fetch_one, slug, tids): (idx, slug)
            for idx, slug, tids in tasks
            if tids
        }
        for fut in as_completed(futs):
            idx, slug = futs[fut]
            _, tot_all, tot_c15, top3 = fut.result()
            results[slug] = (idx, tot_all, tot_c15, top3)
            print(f"{idx} {slug:36s} | all={tot_all:>9,} | c>15={tot_c15:>7,} | {top3}", flush=True)

    short = []
    ok = 0
    for field in NEW_36_FIELDS:
        slug = field["slug"]
        _idx, _all, c15, _top = results.get(slug, (field["index"], 0, 0, "NO TOPICS"))
        floor = MIN_CITED.get(slug, 5000)
        if c15 > 0:
            ok += 1
        if c15 < floor:
            short.append(f"{slug} ({c15}<{floor})")
    print(f"\nCached {ok}/36 to {CACHE_DIR}")
    if short:
        print("Below floor:", ", ".join(short))


if __name__ == "__main__":
    main()
