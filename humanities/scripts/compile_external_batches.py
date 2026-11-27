#!/usr/bin/env python3
"""Compile verified external counts from retrieved official/republication extracts.

Percentages are never computed here. Sums of listed official visitor counts are
labeled as sums. Missing series stay null.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from parse_prize_wikitext import (
    econ_wt,
    film_counts,
    holberg_counts,
    kluge_counts,
    load_wikitext,
    nobel_counts,
    pritzker_counts,
    rounded,
)

RAW = Path(__file__).resolve().parent / "external_raw"
OUT = Path(__file__).resolve().parent

CC = {
    "United States": "US",
    "United States of America": "US",
    "USA": "US",
    "United Kingdom": "GB",
    "UK": "GB",
    "China": "CN",
    "China (Mainland)": "CN",
    "Mainland China": "CN",
    "Hong Kong": "HK",
    "Hong Kong SAR": "HK",
    "Hong Kong SAR, China": "HK",
    "Macao": "MO",
    "Macau": "MO",
    "Taiwan": "TW",
    "France": "FR",
    "Germany": "DE",
    "Federal Republic of Germany": "DE",
    "Italy": "IT",
    "Spain": "ES",
    "Japan": "JP",
    "South Korea": "KR",
    "Korea": "KR",
    "Republic of Korea": "KR",
    "Netherlands": "NL",
    "Switzerland": "CH",
    "Canada": "CA",
    "Australia": "AU",
    "Sweden": "SE",
    "Norway": "NO",
    "Denmark": "DK",
    "Finland": "FI",
    "Austria": "AT",
    "Belgium": "BE",
    "Ireland": "IE",
    "Portugal": "PT",
    "Greece": "GR",
    "Poland": "PL",
    "Czech Republic": "CZ",
    "Hungary": "HU",
    "Russia": "RU",
    "Russian Federation": "RU",
    "USSR": "SU",
    "Soviet Union": "SU",
    "Brazil": "BR",
    "Mexico": "MX",
    "India": "IN",
    "Singapore": "SG",
    "Israel": "IL",
    "Turkey": "TR",
    "Türkiye": "TR",
    "New Zealand": "NZ",
    "South Africa": "ZA",
    "Argentina": "AR",
    "Chile": "CL",
    "Colombia": "CO",
    "Egypt": "EG",
    "Lebanon": "LB",
    "Vatican City": "VA",
    "Luxembourg": "LU",
    "Iceland": "IS",
    "Romania": "RO",
    "Slovakia": "SK",
    "Slovenia": "SI",
    "Croatia": "HR",
    "Serbia": "RS",
    "Bulgaria": "BG",
    "Ukraine": "UA",
    "Estonia": "EE",
    "Latvia": "LV",
    "Lithuania": "LT",
    "Malaysia": "MY",
    "Indonesia": "ID",
    "Thailand": "TH",
    "Vietnam": "VN",
    "Philippines": "PH",
    "Pakistan": "PK",
    "Iran": "IR",
    "Saudi Arabia": "SA",
    "United Arab Emirates": "AE",
    "Qatar": "QA",
    "Jordan": "JO",
    "Nigeria": "NG",
    "Kenya": "KE",
    "Uganda": "UG",
    "Ghana": "GH",
    "Morocco": "MA",
    "Algeria": "DZ",
    "Tunisia": "TN",
    "Peru": "PE",
    "Venezuela": "VE",
    "Uruguay": "UY",
    "Panama": "PA",
    "Chile": "CL",
    "El Salvador": "SV",
    "Benin": "BJ",
    "Senegal": "SN",
    "Sierra Leone": "SL",
    "Madagascar": "MG",
    "Jamaica": "JM",
    "Guyana": "GY",
    "Sri Lanka": "LK",
    "Somalia": "SO",
    "Syria": "SY",
    "Yugoslavia": "YU",
}


def load(name: str) -> dict:
    return json.loads((RAW / name).read_text(encoding="utf-8"))


def full_contents(name: str) -> list[tuple[str, str, str]]:
    data = load(name)
    rows = []
    for result in data.get("results") or []:
        rows.append((result.get("url") or "", result.get("title") or "", result.get("full_content") or ""))
    return rows


def repec_top100() -> dict[str, int]:
    text = full_contents("extract-repec-top.json")[0][2]
    lines = [ln.strip() for ln in text.splitlines() if re.match(r"\|\s*\d+\s*\|", ln.strip())]
    block = []
    prev = 0
    for ln in lines:
        rank = int(re.match(r"\|\s*(\d+)\s*\|", ln).group(1))
        if block and rank <= prev:
            break
        block.append(ln)
        prev = rank
    counts: Counter[str] = Counter()
    unknown = []
    for ln in block:
        rank = int(re.match(r"\|\s*(\d+)\s*\|", ln).group(1))
        if rank > 100:
            break
        cell = ln.split("|")[2]
        cell = re.sub(r"\[[^\]]+\]\([^)]+\)", "", cell).strip()
        match = re.search(r"\(([^)]+)\)\s*$", cell)
        country = match.group(1).strip() if match else cell.split(",")[-1].strip()
        code = CC.get(country)
        if not code:
            unknown.append(country)
            continue
        counts[code] += 1
    if unknown:
        raise SystemExit(f"RePEc unknown countries: {unknown}")
    if sum(counts.values()) != 100:
        raise SystemExit(f"RePEc top 100 parsed {sum(counts.values())}")
    return dict(counts.most_common())


def icj_counts() -> tuple[dict[str, int], int]:
    text = full_contents("extract-icj.json")[0][2]
    countries = re.findall(r"\|# .*?\|\s*######\s+([A-Za-z][A-Za-z .'()-]+?)\s+\|", text)
    counts: Counter[str] = Counter()
    unknown = []
    for country in countries:
        code = CC.get(country.strip())
        if not code:
            unknown.append(country)
            continue
        counts[code] += 1
    if unknown:
        raise SystemExit(f"ICJ unknown countries: {unknown}")
    return dict(counts.most_common()), len(countries)


def museum_top50() -> tuple[dict[str, int], dict[str, int], dict]:
    text = full_contents("extract-museums.json")[0][2]
    start = text.find("Visitors in 2025")
    end = text.find("\n## ", start + 10)
    section = text[start:end if end > start else start + 80000]
    rows = re.findall(
        r"\|\s*\((\d+)\)\s*\|.*?\|\s*\[([^\]]+)\]\([^)]*\)[^\|]*\|\s*([0-9,]+)",
        section,
    )
    museums: Counter[str] = Counter()
    visitors: Counter[str] = Counter()
    unknown = []
    seen = []
    for rank_s, country, visitors_s in rows:
        rank = int(rank_s)
        if rank > 50:
            continue
        seen.append(rank)
        code = CC.get(country.strip())
        if not code:
            unknown.append((rank, country))
            continue
        museums[code] += 1
        visitors[code] += int(visitors_s.replace(",", ""))
    if unknown:
        raise SystemExit(f"Museum unknown countries: {unknown}")
    missing = [i for i in range(1, 51) if i not in seen]
    return dict(museums.most_common()), dict(visitors), {"rows_parsed": len(seen), "missing_ranks": missing}


QS_KEY = [
    ("philosophy", "Philosophy"),
    ("history", "History"),
    ("archaeology", "Archaeology"),
    ("economics", "Economics"),
    ("accounting_finance", "Accounting"),
    ("business_management", "Business"),
    ("politics", "Politics"),
    ("law", "Law"),
    ("social_policy", "Social Policy"),
    ("sociology", "Sociology"),
    ("anthropology", "Anthropology"),
    ("geography", "Geography"),
    ("psychology", "Psychology"),
    ("education", "Education"),
    ("linguistics", "Linguistics"),
    ("modern_languages", "Modern Languages"),
    ("english_literature", "English"),
    ("communication_media", "Communication"),
    ("architecture", "Architecture"),
    ("art_design", "Art & Design"),
    ("history_of_art", "Art History"),
    ("performing_arts", "Performing Arts"),
    ("theology_religion", "Theology"),
]


def parse_qs_page(text: str) -> list[dict]:
    rows = []
    for match in re.finditer(
        r"\|(\d+)\s*(?:=)?\s*\|\[(.*?)\]\([^)]*\)\s*\|\s*([^|]*?)\s*\|",
        text,
    ):
        rank = int(match.group(1))
        name = match.group(2)
        if " logo " in name:
            name = name.split(" logo ", 1)[1]
        name = re.sub(r"\s+", " ", name).strip()
        doubled = re.match(r"^(.+?) \1(?: \(([^)]+)\))?$", name)
        if doubled:
            name = doubled.group(1)
            if doubled.group(2):
                name = f"{name} ({doubled.group(2)})"
        country = re.sub(r"[^\x00-\x7F]+", "", match.group(3)).strip()
        country = country.replace(" ,", ",").strip(" ,")
        code = CC.get(country)
        if not code:
            raise SystemExit(f"QS unknown country {country!r} for {name}")
        rows.append({"rank": rank, "univ": name, "cc": code})
        if len(rows) == 30:
            break
    return rows


def qs_tables() -> dict:
    pages = []
    for filename in (
        "extract-qs-sample.json",
        "extract-qs-b.json",
        "extract-qs-c.json",
        "extract-qs-d.json",
    ):
        pages.extend(full_contents(filename))
    by_title = {title: text for _url, title, text in pages if text}
    out = {}
    for key, needle in QS_KEY:
        title = next((t for t in by_title if needle in t), None)
        if not title:
            out[key] = None
            continue
        rows = parse_qs_page(by_title[title])
        if not rows:
            raise SystemExit(f"{key} parsed 0 rows from {title}")
        out[key] = rows
    return out


def unesco_cultural_mixed() -> tuple[dict[str, int], dict[str, dict[str, int]]]:
    counts: dict[str, int] = {}
    detail: dict[str, dict[str, int]] = {}
    for name in (
        "unesco-parties-a.json",
        "unesco-parties-b.json",
        "unesco-parties-c.json",
        "unesco-parties-d.json",
    ):
        data = json.loads((RAW / name).read_text(encoding="utf-8"))
        for result in data.get("results") or []:
            text = result.get("full_content") or ""
            code = result["url"].rstrip("/").split("/")[-1].upper()
            cultural = re.findall(r"Cultural\s+(\d+)", text)
            if not cultural:
                continue
            natural = re.findall(r"Natural\s+(\d+)", text)
            mixed = re.findall(r"Mixed\s+(\d+)", text)
            record = {
                "cultural": int(cultural[0]),
                "natural": int(natural[0]) if natural else 0,
                "mixed": int(mixed[0]) if mixed else 0,
            }
            detail[code] = record
            counts[code] = record["cultural"] + record["mixed"]
    ordered = dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))
    return ordered, detail


def main() -> None:
    repec = repec_top100()
    icj, icj_n = icj_counts()
    museum_n, museum_vis, museum_meta = museum_top50()
    qs = qs_tables()
    heritage, heritage_detail = unesco_cultural_mixed()
    pages = load_wikitext(
        [
            ("wiki-prizes-1.json", "List of Nobel laureates in Literature"),
            ("wiki-prizes-1.json", "Pritzker Architecture Prize"),
            ("wiki-prizes-2.json", "Holberg Prize"),
            ("wiki-prizes-2.json", "Kluge Prize"),
        ]
    )
    econ_counts, econ_meta = nobel_counts(econ_wt(), 1969, 2025)
    lit_counts, lit_meta = nobel_counts(pages["List of Nobel laureates in Literature"], 1950, 2025)
    pritz_counts, pritz_meta = pritzker_counts(pages["Pritzker Architecture Prize"])
    holberg_c, holberg_meta = holberg_counts(pages["Holberg Prize"])
    kluge_c, kluge_meta = kluge_counts(pages["Kluge Prize"])
    if econ_meta["people"] != 99 or lit_meta["people"] != 78 or holberg_meta["people"] != 22:
        raise SystemExit(f"prize totals drifted {econ_meta['people']} {lit_meta['people']} {holberg_meta['people']}")
    if pritz_meta.get("missing_years"):
        raise SystemExit(f"pritzker missing years {pritz_meta['missing_years']}")
    film_pages = load_wikitext(
        [
            ("wiki-prizes-1.json", "Palme d'Or"),
            ("wiki-prizes-1.json", "Golden Lion"),
            ("wiki-prizes-2.json", "Golden Bear"),
        ]
    )
    palme_c, palme_m = film_counts(film_pages["Palme d'Or"], 1950, 2025)
    lion_c, lion_m = film_counts(film_pages["Golden Lion"], 1950, 2025)
    bear_c, bear_m = film_counts(film_pages["Golden Bear"], 1950, 2025)
    if palme_m["unparsed"] or lion_m["unparsed"] or bear_m["unparsed"]:
        raise SystemExit(f"film rows unparsed {palme_m['unparsed']} {lion_m['unparsed']} {bear_m['unparsed']}")
    skytte_wt = json.loads(
        json.loads((RAW / "wiki-skytte.json").read_text(encoding="utf-8"))["results"][0]["full_content"]
    )["parse"]["wikitext"]["*"]
    skytte_c, skytte_m = nobel_counts(skytte_wt, 1995, 2025)
    if skytte_m.get("unknown") or skytte_m["people"] != 33:
        raise SystemExit(f"skytte {skytte_m}")
    econ_counts = rounded(econ_counts)
    lit_counts = rounded(lit_counts)
    pritz_counts = rounded(pritz_counts)
    holberg_c = rounded(holberg_c)
    kluge_c = rounded(kluge_c)
    palme_c, lion_c, bear_c = rounded(palme_c), rounded(lion_c), rounded(bear_c)
    skytte_c = rounded(skytte_c)

    def _shares_match(counts: dict, total: int, label: str) -> None:
        got = round(sum(counts.values()), 3)
        if got != total:
            raise SystemExit(f"{label} share sum {got} != {total}")

    _shares_match(econ_counts, econ_meta["people"], "econ")
    _shares_match(lit_counts, lit_meta["people"], "lit")
    _shares_match(pritz_counts, pritz_meta["people"], "pritzker")
    _shares_match(holberg_c, holberg_meta["people"], "holberg")
    _shares_match(kluge_c, kluge_meta["people"], "kluge")
    _shares_match(palme_c, palme_m["films"], "palme")
    _shares_match(lion_c, lion_m["films"], "lion")
    _shares_match(bear_c, bear_m["films"], "bear")
    _shares_match(skytte_c, skytte_m["people"], "skytte")
    merged = Counter({"US": 5, "CA": 1, "GB": 1, "AU": 1, "JP": 1})
    merged.update(kluge_c)
    _shares_match(merged, 9 + kluge_meta["people"], "berggruen+kluge")

    batch1 = {
        "_meta": {
            "batch": "1/3",
            "rule": "Raw official counts only. No percentages. Null means the retrieved source did not contain a complete authoritative country table.",
            "compiled_from": "scripts/external_raw extracts and searches, November 2026",
        },
        "unesco_cultural_heritage": {
            "source": "UNESCO World Heritage Centre, State Party pages",
            "source_url": "https://whc.unesco.org/en/statesparties/",
            "year": "2026",
            "unit": "cultural sites plus mixed sites",
            "counts": heritage,
            "breakdown": heritage_detail,
            "note": "Each number is cultural plus mixed on that State Party page. A missing Mixed heading is treated as zero. These are the live pages, so they include inscriptions from the 2026 session, not the July 2025 snapshot. Belgium is 15 cultural and Morocco is 9 cultural on those pages. Countries at or below 15 are kept because the pages returned counts; they sit below the 16-site cluster of CZ, PL and PT.",
        },
        "unesco_translation_source_lang": {
            "source": "UNESCO Index Translationum statistics page, TOP 50 original language, as archived",
            "source_url": "https://web.archive.org/web/20220810084259/https://www.unesco.org/xtrans/bsstatexp.aspx?crit1L=3&nTyp=min&topN=50",
            "year": "cumulative Index (not a 2024 or 2025 annual flow; UNESCO in 2026 described the open dataset as the 1978-2008 bibliography)",
            "unit": "recorded translations of works originally in that language",
            "counts": None,
            "by_original_language_top15": {
                "English": 1266110,
                "French": 226123,
                "German": 208240,
                "Russian": 103624,
                "Italian": 69555,
                "Spanish": 54588,
                "Swedish": 39984,
                "Japanese": 29246,
                "Danish": 21252,
                "Latin": 19972,
                "Dutch": 19667,
                "Greek, Ancient (to 1453)": 18077,
                "Czech": 17161,
                "Polish": 14663,
                "Norwegian": 14276,
            },
            "publishing_country_top10_not_source": {
                "note": "This UNESCO country table counts where the translation was published. It is not a source-country table. English has no single ISO country.",
                "counts": {
                    "DE": 269724,
                    "ES": 232853,
                    "FR": 198574,
                    "JP": 130496,
                    "SU": 92734,
                    "NL": 90560,
                    "PL": 77716,
                    "SE": 73230,
                    "DK": 70607,
                    "CN": 67304,
                },
            },
            "note": "Country-coded source counts are null. The authoritative aggregate is by original language.",
        },
        "wipo_hague_industrial_design": {
            "source": "WIPO Hague Yearly Review 2026, international applications for the top 20 origins, 2025",
            "source_url": "https://www.wipo.int/edocs/pubdocs/en/wipo-pub-930-2026-en-hague-yearly-review-2026.pdf",
            "year": "2025",
            "unit": "international applications (not designs contained in those applications)",
            "counts": {
                "CN": 2844,
                "US": 1109,
                "DE": 884,
                "KR": 765,
                "CH": 708,
                "IT": 605,
                "JP": 554,
                "FR": 546,
                "GB": 274,
                "NL": 230,
                "SE": 158,
                "DK": 157,
                "TR": 141,
                "ES": 127,
                "CA": 115,
            },
            "note": "Origin is the applicant address. Netherlands is the Kingdom of the Netherlands. A separate WIPO series counts designs contained in applications (China 5,911 designs in 2025) and is not used here.",
        },
        "unctad_creative_exports": {
            "source": "UNCTAD Creative Economy Outlook 2024, Figure 26 and Tables 5-6, creative goods exports",
            "source_url": "https://unctad.org/system/files/official-document/ditctsce2024d2_ch02_en.pdf",
            "year": "2022",
            "unit": "billion USD",
            "counts": {
                "CN": 249.9,
                "US": 45.6,
                "IT": 38.7,
                "FR": 30.2,
                "HK": 29.3,
                "DE": 29.2,
                "IN": 21.0,
                "KR": 18.2,
                "GB": 17.4,
                "AE": 17.4,
                "CH": 17.0,
                "TR": 15.9,
                "VN": 15.9,
                "NL": 13.7,
                "PL": 13.5,
            },
            "year_2024_partial_billion_usd": {"CN": 217, "US": 47, "IT": 43, "FR": 41},
            "note": "The 2022 tables are the latest UNCTAD ranking that prints a value for each of the top 15. Hong Kong is listed separately from China. A later UNCTADstat note dated 2 April 2026 prints only four 2024 values (China 217, United States 47, Italy 43, France 41) and those are kept beside the 2022 ranking, not mixed into it.",
        },
        "repec_econ_top100": {
            "source": "RePEc/IDEAS Top Economic Institutions",
            "source_url": "https://ideas.repec.org/top/top.inst.all.html",
            "year": "2026-10",
            "unit": "ranked institutional entities in the top 100 (departments, schools, and institutes are separate rows)",
            "counts": repec,
            "note": "October 2026 ranking. NBER, IMF, World Bank, central-bank research units and university departments each occupy their own row. Countries with zero rows in the top 100 are omitted. China has no row in this top 100.",
        },
        "utd_business_top100": {
            "source": "UT Dallas Naveen Jindal School of Management, 2025 UTD Top 100 Business School Research Rankings, worldwide",
            "source_url": "https://jindal.utdallas.edu/news/2025-utd-top-100-business-school-research-rankings/",
            "year": "2025",
            "window": "rolling five-year ranking released March 2025; the March 2026 release is explicitly titled 2021-2025, so this release is the preceding window",
            "unit": "business schools in the worldwide top 100",
            "counts": {
                "US": 64,
                "CN": 10,
                "GB": 8,
                "CA": 5,
                "SG": 3,
                "NL": 2,
                "FR": 2,
                "AT": 1,
                "IT": 1,
                "AU": 1,
                "DK": 1,
                "ES": 1,
                "DE": 1,
            },
            "note": "Country totals are the sentence in the 25 March 2025 Jindal School release. They sum to 100.",
        },
        "global_think_tanks_top100": {
            "source": "University of Pennsylvania TTCSP, 2020 Global Go To Think Tank Index Report, Countries with the Largest Number of Think Tanks",
            "source_url": "https://repository.upenn.edu/items/9f1730fa-da55-40bd-a1f4-1c2b2346b753",
            "year": "2020",
            "unit": "think tanks in the TTCSP database (inventory, not seats in the Top 100 ranking)",
            "counts": {
                "US": 2203,
                "CN": 1413,
                "IN": 612,
                "GB": 515,
                "KR": 412,
                "FR": 275,
                "DE": 266,
                "AR": 262,
                "BR": 190,
                "VN": 180,
                "IT": 153,
                "RU": 143,
                "JP": 137,
                "MX": 109,
                "ZA": 102,
            },
            "note": "Last published edition. James McGann died in 2021 and Penn Libraries states the Index has not been updated. These are database totals, not the number of institutions inside the worldwide Top 100 table. The Top 100 seat table was not retrieved in full.",
        },
        "icj_judges_1946_2025": {
            "source": "International Court of Justice, All Members",
            "source_url": "https://www.icj-cij.org/all-members",
            "year": "1946-2025",
            "unit": "persons who have been members of the Court (one count per person, not per term)",
            "total_persons": icj_n,
            "counts": icj,
            "note": "Counted from the official all-members table. USSR is SU and is not merged with the Russian Federation. Yugoslavia is YU. Federal Republic of Germany is merged into DE. Judges whose terms begin in 2025 (Hmoud, Okowa) are included. This is person-counts, not seat-years.",
        },
        "icc_arbitration_seats_arbitrators": {
            "source": "ICC Dispute Resolution 2024 Statistics, Annex Table 06, Most frequent nationalities",
            "source_url": "https://iccwbo.org/wp-content/uploads/sites/3/2025/06/2024-Statistics_ICC_Dispute-Resolution_992.pdf",
            "year": "2024",
            "unit": "confirmations and appointments of arbitrators",
            "total_confirmations_appointments": 1427,
            "individual_arbitrators": 1020,
            "counts": {
                "GB": 180,
                "US": 115,
                "FR": 99,
                "CH": 97,
                "BR": 88,
                "DE": 81,
                "ES": 70,
                "MX": 44,
                "IT": 43,
                "AU": 36,
                "AT": 33,
                "BE": 31,
                "CO": 30,
                "LB": 28,
                "CA": 27,
            },
            "note": "Top 15 of Table 06. These are arbitrator confirmations/appointments, not parties. The narrative's rounded 'United Kingdom 13%' is 180/1427 in the table (12.61% as printed by ICC).",
        },
        "top_museums_attendance": {
            "source": "Wikipedia List of most-visited art museums, Visitors in 2025 section, citing The Art Newspaper survey published March 2026",
            "source_url": "https://en.wikipedia.org/wiki/List_of_most-visited_art_museums",
            "year": "2025",
            "unit": "museums ranked 50 or better, and the sum of the visitor counts printed on those rows",
            "museums": museum_n,
            "attendance_sum_visitors": museum_vis,
            "table_audit": museum_meta,
            "omitted_from_wikipedia_table": {
                "rank": 49,
                "museum": "Art Institute of Chicago",
                "cc": "US",
                "visitors": 1503406,
                "source_url": "https://www.nyculturebeat.com/index.php?mid=Art2&document_srl=4180306",
            },
            "note": "The summed counts are only the rows present in the Wikipedia 2025 table, which skips rank 49. A reprint of The Art Newspaper 2025 survey places the Art Institute of Chicago there with 1,503,406 visitors. That one museum is recorded separately and is not folded into the Wikipedia sums, because several surrounding Wikipedia rows still print 2024 visitor figures and do not match the 2025 survey. Hong Kong and Taiwan stay HK and TW.",
        },
    }

    batch2 = {
        "_meta": {
            "batch": "2/3",
            "rule": "Country counts are filled only when a retrieved complete laureate table included nationality. Official headline totals that lack a nationality column do not become country counts.",
        },
        "nobel_economics_1969_2025": {
            "source": "Wikipedia list of Nobel Memorial Prize laureates in Economic Sciences, country column",
            "source_url": "https://en.wikipedia.org/wiki/List_of_Nobel_Memorial_Prize_laureates_in_Economic_Sciences",
            "window": "1969-2025",
            "total_laureates": econ_meta["people"],
            "counts": econ_counts,
            "note": "2026 laureates Robert E. Hall and Michael Woodford are excluded. A person with two country flags is split 0.5/0.5. Leonid Kantorovich is counted under SU from the Soviet Union flag. The Nobel site states 101 laureates from 1969 through 2026, which leaves 99 for 1969-2025.",
        },
        "nobel_literature_1950_2025": {
            "source": "Wikipedia list of Nobel laureates in Literature, country column",
            "source_url": "https://en.wikipedia.org/wiki/List_of_Nobel_laureates_in_Literature",
            "window": "1950-2025",
            "total_laureates": lit_meta["people"],
            "counts": lit_counts,
            "note": "2026 laureate Anne Carson is excluded. Two flags on one row are split 0.5/0.5. Gao Xingjian is China and France. A decorative ROC flag icon next to those two flags is not a third country.",
        },
        "pritzker_architecture_1979_2025": {
            "source": "Wikipedia, Pritzker Architecture Prize winners table",
            "source_url": "https://en.wikipedia.org/wiki/Pritzker_Architecture_Prize",
            "window": "1979-2025",
            "total_laureates": pritz_meta["people"],
            "counts": pritz_counts,
            "note": "Every year from 1979 through 2025 has a row. Shared prizes count each named architect. Two nationalities on one person are split 0.5/0.5, including Zaha Hadid (GB/IQ) and Francis Kere (BF/DE).",
        },
        "cannes_palme_dor_1950_2025": {
            "source": "Wikipedia, Palme d'Or winners tables, production-country column",
            "source_url": "https://en.wikipedia.org/wiki/Palme_d%27Or",
            "window": "1950-2025",
            "total_laureates": palme_m["films"],
            "counts": palme_c,
            "note": "Each winning film counts 1. A co-production listed as several countries is split equally. The page's winners tables include the festival's top prize in years it was called the Grand Prix. 1950 was not held, 1968 and 2020 were cancelled, so those years are not films. Tied years count each film.",
        },
        "venice_golden_lion_1950_2025": {
            "source": "Wikipedia, Golden Lion winners tables, production-country column",
            "source_url": "https://en.wikipedia.org/wiki/Golden_Lion",
            "window": "1950-2025",
            "total_laureates": lion_m["films"],
            "counts": lion_c,
            "note": "Each winning film counts 1. Co-productions are split equally. Years the table marks as no award or not competitive are omitted: 1953, 1956, and 1969-1979.",
        },
        "berlin_golden_bear_1950_2025": {
            "source": "Wikipedia, Golden Bear winners tables, production-country column",
            "source_url": "https://en.wikipedia.org/wiki/Golden_Bear",
            "window": "1950-2025",
            "total_laureates": bear_m["films"],
            "counts": bear_c,
            "note": "The prize begins in 1951. 1970 is marked no award. From 1951 to 1955 the table lists several category Golden Bears in one year, and each of those films is counted. Later years are one best-film bear, except ties. Co-productions are split equally.",
        },
        "skytte_political_science_1995_2025": {
            "source": "Wikipedia, Johan Skytte Prize recipients table, country column",
            "source_url": "https://en.wikipedia.org/wiki/Johan_Skytte_Prize_in_Political_Science",
            "window": "1995-2025",
            "total_laureates": skytte_m["people"],
            "counts": skytte_c,
            "note": "2026 laureate Seyla Benhabib is excluded. 2011 and 2023 each have two laureates. Several flags on one person are split equally, including Linz (DE/ES/US) and Lijphart (NL/GB/US).",
        },
        "holberg_prize_2004_2025": {
            "source": "Wikipedia, Holberg Prize laureate table",
            "source_url": "https://en.wikipedia.org/wiki/Holberg_Prize",
            "window": "2004-2025",
            "total_laureates": holberg_meta["people"],
            "counts": holberg_c,
            "note": "One laureate in every year from 2004 through 2025. Two flags on one row are split 0.5/0.5.",
        },
        "berggruen_and_kluge_prizes": {
            "source": "Berggruen Prize table plus Kluge Prize past-winners table",
            "source_url": "https://en.wikipedia.org/wiki/Kluge_Prize",
            "window": "Berggruen 2016-2025 plus Kluge 2003-2025",
            "total_laureates": 9 + kluge_meta["people"],
            "counts": dict(merged.most_common()),
            "kluge_counts": kluge_c,
            "note": "The two prizes are added as separate awards. Kluge counts come from the Wikipedia past-winners table and stop before its 2026 row. Berggruen 2024 had no award. A person who won both would be counted twice; none of the named Berggruen laureates appears on the Kluge table.",
        },
        "berggruen_prize_2016_2025": {
            "source": "Wikipedia, Berggruen Prize for Philosophy and Culture, laureate table",
            "source_url": "https://en.wikipedia.org/wiki/Berggruen_Prize",
            "window": "2016-2025",
            "total_laureates": 9,
            "counts": {"US": 5, "CA": 1, "GB": 1, "AU": 1, "JP": 1},
            "note": "2024 is printed as no award and is not a laureate. Nine awards: Taylor CA 2016, O'Neill GB 2017, Nussbaum US 2018, Ginsburg US 2019, Farmer US 2020, Singer AU 2021, Karatani JP 2022, Collins US 2023, Sandel US 2025. This is not the Kluge Prize.",
        },
        "rumelhart_prize_2001_2025": {
            "source": "Wikipedia recipient list through 2024, plus the Cognitive Science Society page for the 2025 recipient; nationality from each person's Wikipedia lead, infobox, category, or CV",
            "source_url": "https://en.wikipedia.org/wiki/Rumelhart_Prize",
            "window": "2001-2025",
            "total_laureates": 25,
            "counts": {"US": 18, "GB": 2.5, "IL": 2, "FR": 1, "CA": 1, "IN": 0.5},
            "note": "The prize table itself has institutes, not nationality. Nationality is taken from each biography: Hinton is British-Canadian (0.5/0.5); Newcombe is Canadian-American (0.5/0.5); Joshi is classified by Wikipedia as both an American and an Indian computer scientist (0.5/0.5); Ullman is in the category Israeli computer scientists; Pearl is described as Israeli; Dayan as British; Chater as English (GB); Dehaene as French. Michelene Chi's CV states she is a naturalized U.S. citizen. Smolensky and Goldin-Meadow are described as American on the German Wikipedia. Anderson is described as a Canadian-born American and is counted as US. Nora Newcombe (2025) is on the Cognitive Science Society page and was not yet on the English Wikipedia recipient table.",
        },
    }

    batch3 = {
        "_meta": {
            "batch": "3/3",
            "source": "QS World University Rankings by Subject 2025, ranks and overall scores as republished by XuanXiao",
            "source_pattern": "https://xuanxiao.org/en/rankings/qs/subject/{slug}/2025",
            "official_page": "https://www.topuniversities.com/university-subject-rankings/philosophy/2025",
            "note": "Each list is the first 30 universities in the XuanXiao table. Tied universities keep the official shared rank. XuanXiao states that it reproduces QS public ranks and scores. The official TopUniversities subject pages are dynamically rendered and did not return the row table in this pass. Philosophy top 10 was cross-checked against the TopUniversities narrative (NYU first; US, UK, Germany, Australia and Canada in the top 10). Hong Kong is HK when the table says Hong Kong rather than China.",
            "subjects_filled": sum(1 for rows in qs.values() if rows),
            "short_lists": {k: len(v) for k, v in qs.items() if v and len(v) < 30},
            "history_of_art_note": "Art History publishes exact ranks through 20. Positions 21-50 are a single band on the XuanXiao table, with no order inside the band, so those universities are not assigned ranks 21-30.",
        },
        **qs,
    }

    (OUT / "external_batch1_official_indicators.json").write_text(
        json.dumps(batch1, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "external_batch2_prizes.json").write_text(
        json.dumps(batch2, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / "external_batch3_qs_top30.json").write_text(
        json.dumps(batch3, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("repec", sum(repec.values()), repec)
    print("icj", icj_n, icj)
    print("museums", museum_meta, museum_n)
    print("qs", {k: (len(v) if v else None) for k, v in qs.items()})


if __name__ == "__main__":
    main()
