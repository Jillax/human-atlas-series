#!/usr/bin/env python3
"""Count prize nationalities from downloaded Wikipedia wikitext. No percentages."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

RAW = Path(__file__).resolve().parent / "external_raw"

NAME_TO_CC = {
    "United States": "US",
    "United States of America": "US",
    "USA": "US",
    "U.S.": "US",
    "U.S.A.": "US",
    "America": "US",
    "United Kingdom": "GB",
    "UK": "GB",
    "Great Britain": "GB",
    "Britain": "GB",
    "England": "GB",
    "Scotland": "GB",
    "Wales": "GB",
    "France": "FR",
    "Germany": "DE",
    "West Germany": "DE",
    "Federal Republic of Germany": "DE",
    "East Germany": "DD",
    "German Democratic Republic": "DD",
    "Italy": "IT",
    "Spain": "ES",
    "Japan": "JP",
    "China": "CN",
    "People's Republic of China": "CN",
    "Republic of China": "TW",
    "Taiwan": "TW",
    "Hong Kong": "HK",
    "South Korea": "KR",
    "Korea": "KR",
    "Republic of Korea": "KR",
    "North Korea": "KP",
    "Netherlands": "NL",
    "The Netherlands": "NL",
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
    "Republic of Ireland": "IE",
    "Portugal": "PT",
    "Greece": "GR",
    "Poland": "PL",
    "Czech Republic": "CZ",
    "Czechoslovakia": "CS",
    "Slovakia": "SK",
    "Hungary": "HU",
    "Russia": "RU",
    "Russian Federation": "RU",
    "Soviet Union": "SU",
    "USSR": "SU",
    "Yugoslavia": "YU",
    "Brazil": "BR",
    "Mexico": "MX",
    "India": "IN",
    "Israel": "IL",
    "Turkey": "TR",
    "Türkiye": "TR",
    "Iran": "IR",
    "Iraq": "IQ",
    "Egypt": "EG",
    "South Africa": "ZA",
    "Nigeria": "NG",
    "Argentina": "AR",
    "Chile": "CL",
    "Colombia": "CO",
    "Peru": "PE",
    "Cuba": "CU",
    "New Zealand": "NZ",
    "Iceland": "IS",
    "Luxembourg": "LU",
    "Romania": "RO",
    "Bulgaria": "BG",
    "Albania": "AL",
    "Serbia": "RS",
    "Croatia": "HR",
    "Bosnia and Herzegovina": "BA",
    "Slovenia": "SI",
    "North Macedonia": "MK",
    "Macedonia": "MK",
    "Ukraine": "UA",
    "Belarus": "BY",
    "Estonia": "EE",
    "Latvia": "LV",
    "Lithuania": "LT",
    "Georgia": "GE",
    "Armenia": "AM",
    "Cyprus": "CY",
    "Malta": "MT",
    "Lebanon": "LB",
    "Syria": "SY",
    "Jordan": "JO",
    "Palestine": "PS",
    "State of Palestine": "PS",
    "Algeria": "DZ",
    "Morocco": "MA",
    "Tunisia": "TN",
    "Senegal": "SN",
    "Benin": "BJ",
    "Burkina Faso": "BF",
    "Ghana": "GH",
    "Kenya": "KE",
    "Tanzania": "TZ",
    "Uganda": "UG",
    "Ethiopia": "ET",
    "Cameroon": "CM",
    "Ivory Coast": "CI",
    "Côte d'Ivoire": "CI",
    "Pakistan": "PK",
    "Bangladesh": "BD",
    "Sri Lanka": "LK",
    "Nepal": "NP",
    "Thailand": "TH",
    "Vietnam": "VN",
    "Viet Nam": "VN",
    "Indonesia": "ID",
    "Malaysia": "MY",
    "Philippines": "PH",
    "Singapore": "SG",
    "Guatemala": "GT",
    "Venezuela": "VE",
    "Uruguay": "UY",
    "Bolivia": "BO",
    "Ecuador": "EC",
    "Paraguay": "PY",
    "Dominican Republic": "DO",
    "Haiti": "HT",
    "Jamaica": "JM",
    "Trinidad and Tobago": "TT",
    "Costa Rica": "CR",
    "Panama": "PA",
    "Nicaragua": "NI",
    "El Salvador": "SV",
    "Honduras": "HN",
    "Afghanistan": "AF",
    "Saudi Arabia": "SA",
    "Qatar": "QA",
    "United Arab Emirates": "AE",
    "Kuwait": "KW",
    "Bahrain": "BH",
    "Oman": "OM",
    "Yemen": "YE",
    "Libya": "LY",
    "Sudan": "SD",
    "Zimbabwe": "ZW",
    "Mozambique": "MZ",
    "Angola": "AO",
    "Mali": "ML",
    "Burkina Faso": "BF",
    "Mauritania": "MR",
    "Madagascar": "MG",
    "Cambodia": "KH",
    "Laos": "LA",
    "Myanmar": "MM",
    "Burma": "MM",
    "Mongolia": "MN",
    "Kazakhstan": "KZ",
    "Uzbekistan": "UZ",
    "Azerbaijan": "AZ",
    "Kyrgyzstan": "KG",
    "Tajikistan": "TJ",
    "Turkmenistan": "TM",
    "Moldova": "MD",
    "Kosovo": "XK",
    "Puerto Rico": "PR",
    "Stateless": "XX",
    "Saint Lucia": "LC",
    "Mauritius": "MU",
    "French Fourth Republic": "FR",
    "Francoist Spain": "ES",
    "Irish Free State": "IE",
}


def load_wikitext(paths_titles: list[tuple[str, str]]) -> dict[str, str]:
    found = {}
    for filename, title in paths_titles:
        data = json.loads((RAW / filename).read_text(encoding="utf-8"))
        for result in data["results"]:
            parsed = json.loads(result["full_content"])
            if parsed["parse"]["title"] == title:
                found[title] = parsed["parse"]["wikitext"]["*"]
    return found


def econ_wt() -> str:
    data = json.loads((RAW / "wiki-nobel-econ.json").read_text(encoding="utf-8"))
    return json.loads(data["results"][0]["full_content"])["parse"]["wikitext"]["*"]


def flags_in(text: str) -> list[str]:
    text = re.sub(r"\{\{flagicon\|[^}]+\}\}", "", text)
    return re.findall(r"\{\{flag(?:deco|country)?\|([^}|]+)", text)


def split_places(cell: str) -> list[str]:
    cell = strip_refs(cell)
    cell = re.sub(r"<br\s*/?>", "/", cell, flags=re.I)
    cell = re.sub(r"\{\{flag\|([^}|]+)\}\}", r"/\1/", cell)
    cell = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", cell)
    cell = re.sub(r"\[\[([^\]]+)\]\]", r"\1", cell)
    cell = re.sub(r"<[^>]+>", " ", cell)
    cell = cell.replace("&nbsp;", " ")
    parts = re.split(r"\s*/\s*|\s+and\s+", cell)
    cleaned = []
    for part in parts:
        part = re.sub(r"\{\{[^}]+\}\}", "", part)
        part = re.sub(r"<[^>]+>", "", part)
        part = part.strip(" *'|\n\t()")
        if part:
            cleaned.append(part)
    return cleaned


def add_places(counter: Counter, weight_meta: dict, places: list[str], where: str) -> None:
    codes = []
    for place in places:
        code = NAME_TO_CC.get(place)
        if not code:
            weight_meta.setdefault("unknown", []).append(f"{where}: {place}")
            return
        codes.append(code)
    if not codes:
        return
    share = 1.0 / len(codes)
    for code in codes:
        counter[code] += share
    if len(codes) > 1:
        weight_meta["split_rows"] = weight_meta.get("split_rows", 0) + 1


def prize_year_in_row(row: str) -> int | None:
    id_year = re.search(r'id="(\d{4})"', row)
    if id_year:
        return int(id_year.group(1))
    link_year = re.search(r"\[\[(\d{4}) Nobel Prize", row)
    if link_year:
        return int(link_year.group(1))
    cell_year = re.search(r"^\|\s*(?:rowspan=\d+\s*\|)?\s*(19\d\d|20\d\d)\s*$", row, re.M)
    if cell_year:
        return int(cell_year.group(1))
    scope_year = re.search(r'!\s*scope="row"\|\s*(19\d\d|20\d\d)\b', row)
    if scope_year:
        return int(scope_year.group(1))
    bang_year = re.search(r"^!\s*(?:rowspan=\d+\s*\|)?\s*(19\d\d|20\d\d)\s*$", row, re.M)
    if bang_year:
        return int(bang_year.group(1))
    return None


def nobel_counts(wt: str, start: int, end: int) -> tuple[Counter, dict]:
    marker = "==Laureates==" if "==Laureates==" in wt else "== Laureates =="
    section = wt.split(marker, 1)[-1]
    table = section[section.find("{|"):].split("\n|}", 1)[0]
    rows = re.split(r"\n\|-", table)
    year = None
    carry: list[str] = []
    counter: Counter = Counter()
    meta = {"people": 0, "split_rows": 0}
    for row in rows:
        found_year = prize_year_in_row(row)
        if found_year:
            year = found_year
        if year is None or year < start or year > end:
            continue
        if "sortname|" not in row and found_year is None:
            continue
        if "sortname|" not in row and not flags_in(row.split('|"', 1)[0]):
            continue
        head = row.split('|"', 1)[0]
        places = flags_in(head)
        if places:
            span = re.search(r"rowspan=(\d+)\s*\|\s*\{\{flag\|", head)
            if span:
                carry = places * (int(span.group(1)) - 1)
            else:
                carry = []
        elif carry:
            places = [carry.pop(0)]
        if not places:
            meta.setdefault("unknown", []).append(f"{year}: no flag")
            continue
        add_places(counter, meta, places, str(year))
        meta["people"] += 1
    return counter, meta


def strip_refs(text: str) -> str:
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.S)
    text = re.sub(r"<ref[^>]*/>", "", text)
    return text


def visible_year(line: str) -> int | None:
    lowered = line.lower()
    if "sortname" in lowered or "file:" in lowered or "<ref" in lowered or "http" in lowered:
        return None
    linked = re.search(r"\|((?:19|20)\d\d)\]\]", line)
    if linked and "film" not in lowered:
        return int(linked.group(1))
    text = line.strip().lstrip("|!").strip()
    text = re.sub(r'^rowspan="?\d+"?\s*\|', "", text).strip()
    text = re.sub(r'^style="[^"]*"\s*\|', "", text).strip()
    matched = re.match(r"((?:19|20)\d\d)", text)
    if matched and len(text) < 80:
        return int(matched.group(1))
    return None


def pritzker_counts(wt: str) -> tuple[Counter, dict]:
    marker = "Pritzker Architecture Prize winners"
    table = wt.split(marker, 1)[-1]
    table = table.split("\n==", 1)[0]
    counter: Counter = Counter()
    meta = {"people": 0, "split_rows": 0}
    year = None
    for row in table.split("\n|-"):
        for line in row.splitlines():
            found = visible_year(line)
            if found and 1979 <= found <= 2030:
                year = found
                break
        if year is None or year > 2025 or year < 1979:
            continue
        if "sortname|" not in row and "scope=row" not in row and 'scope="row"' not in row:
            continue
        places = None
        for cell in re.split(r"\|\||\n\|", row):
            candidate = split_places(cell)
            if candidate and all(place in NAME_TO_CC for place in candidate):
                places = candidate
                break
        if not places:
            meta.setdefault("unknown", []).append(f"{year}: no nationality cell")
            continue
        before = len(meta.get("unknown") or [])
        add_places(counter, meta, places, str(year))
        if len(meta.get("unknown") or []) > before:
            continue
        name_line = next(
            (line for line in row.splitlines() if "scope=row" in line or 'scope="row"' in line),
            "",
        )
        names = name_line.count("sortname|") + len(re.findall(r"\[\[[^\]]+\]\]", name_line))
        if names == 0:
            names = 1
        meta.setdefault("years", []).append(year)
        meta["people"] += names
        extra = names - 1
        for _ in range(extra):
            add_places(counter, meta, places, str(year))
    return counter, meta


def holberg_counts(wt: str) -> tuple[Counter, dict]:
    return nobel_counts(wt, 2004, 2025)


def kluge_counts(wt: str) -> tuple[Counter, dict]:
    table = wt.split("==Past winners==", 1)[-1]
    table = table[table.find("{|"):].split("\n|}", 1)[0]
    counter: Counter = Counter()
    meta = {"people": 0, "split_rows": 0}
    year = None
    for row in table.split("\n|-"):
        row = strip_refs(row)
        found = None
        for line in row.splitlines():
            maybe = visible_year(line)
            if maybe:
                found = maybe
                break
            span = re.search(r'rowspan="\d+"\s*\|\s*(19\d\d|20\d\d)', line)
            if span:
                found = int(span.group(1))
                break
        if found:
            year = found
        if year is None or year < 2003 or year > 2025:
            continue
        places = []
        for line in row.splitlines():
            text = line.strip().lstrip("|").strip()
            text = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", r"\1", text)
            if text in NAME_TO_CC:
                places.append(text)
        if not places:
            continue
        add_places(counter, meta, places, str(year))
        meta["people"] += 1
    return counter, meta


def film_year(row: str) -> int | None:
    match = re.search(r"Festival\|(\d{4})\]\]", row)
    if match:
        return int(match.group(1))
    match = re.search(r"!\s*(?:rowspan=\"?\d+\"?\s*)?(?:style=\"[^\"]*\"\s*)?\|\s*(\d{4})\b", row)
    if match:
        return int(match.group(1))
    return None


def film_countries(row: str) -> tuple[list[str], int] | None:
    row = strip_refs(row)
    if re.search(r"no award|not competitive|were not competitive|cancelled|not so far managed", row, re.I):
        return None
    for line in row.splitlines():
        lowered = line.lower()
        if "sort" in lowered or "file:" in lowered or "http" in lowered or "cite" in lowered:
            continue
        span_match = re.search(r'rowspan="(\d+)"', line)
        text = re.sub(r"^!?\s*\|?\s*(?:rowspan=\"?\d+\"?\s*\|)?", "", line.strip())
        text = re.sub(r"\{\{[^}]+\}\}", "", text)
        text = re.sub(r"<[^>]+>", "", text)
        text = text.strip(" |")
        if not text or len(text) > 90:
            continue
        if text in NAME_TO_CC:
            parts = [text]
        else:
            parts = [part.strip() for part in re.split(r",|/", text) if part.strip()]
        if parts and all(part in NAME_TO_CC for part in parts):
            span = int(span_match.group(1)) if span_match else 1
            return parts, span
    return None


def film_counts(wt: str, start: int, end: int) -> tuple[Counter, dict]:
    counter: Counter = Counter()
    meta = {"films": 0, "split_rows": 0, "tables": 0, "years": [], "unparsed": []}
    for table in wt.split("{|")[1:]:
        body = table.split("\n|}", 1)[0]
        head = body.split("\n|-", 1)[0]
        if "production country" not in head.lower():
            continue
        # The short duplicate header at the bottom of Palme d'Or has no data rows.
        if "!!" in head and "scope=" not in head:
            continue
        meta["tables"] += 1
        year = None
        carry: list[str] | None = None
        carry_left = 0
        for row in body.split("\n|-"):
            found = film_year(row)
            if found:
                year = found
            if year is None or year < start or year > end:
                continue
            parsed = film_countries(row)
            if parsed:
                places, span = parsed
                carry = places if span > 1 else None
                carry_left = span - 1 if span > 1 else 0
            elif carry_left and carry and ("sortname" in row or "[[" in row):
                places = carry
                carry_left -= 1
            else:
                if found and "sortname" in row:
                    meta["unparsed"].append(year)
                continue
            add_places(counter, meta, places, str(year))
            meta["films"] += 1
            meta["years"].append(year)
    return counter, meta


def rounded(counter: Counter, places: int = 3) -> dict:
    """Equal shares, written so the published figures sum to the exact total.

    A three-country film is one third each. Thousandths cannot hold one third,
    so the leftover thousandths go to the countries with the largest remainders.
    """
    scale = 10 ** places
    total = sum(counter.values())
    target = int(round(total * scale))
    floors: dict[str, int] = {}
    remainders: list[tuple[float, str]] = []
    for code, value in counter.items():
        scaled = value * scale
        base = int(scaled)
        floors[code] = base
        remainders.append((scaled - base, code))
    shortfall = target - sum(floors.values())
    remainders.sort(key=lambda item: (item[0], item[1]), reverse=True)
    for index in range(max(shortfall, 0)):
        floors[remainders[index % len(remainders)][1]] += 1
    ordered = []
    for code, _value in counter.most_common():
        units = floors[code]
        ordered.append((code, units // scale if units % scale == 0 else units / scale))
    return dict(ordered)


def main() -> None:
    pages = load_wikitext(
        [
            ("wiki-prizes-1.json", "List of Nobel laureates in Literature"),
            ("wiki-prizes-1.json", "Pritzker Architecture Prize"),
            ("wiki-prizes-1.json", "Palme d'Or"),
            ("wiki-prizes-1.json", "Golden Lion"),
            ("wiki-prizes-2.json", "Golden Bear"),
            ("wiki-prizes-2.json", "Holberg Prize"),
            ("wiki-prizes-2.json", "Kluge Prize"),
        ]
    )
    results = {}
    econ, econ_meta = nobel_counts(econ_wt(), 1969, 2025)
    lit, lit_meta = nobel_counts(pages["List of Nobel laureates in Literature"], 1950, 2025)
    pritz, pritz_meta = pritzker_counts(pages["Pritzker Architecture Prize"])
    holberg, holberg_meta = holberg_counts(pages["Holberg Prize"])
    kluge, kluge_meta = kluge_counts(pages["Kluge Prize"])
    palme, palme_meta = film_counts(pages["Palme d'Or"], 1950, 2025)
    lion, lion_meta = film_counts(pages["Golden Lion"], 1950, 2025)
    bear, bear_meta = film_counts(pages["Golden Bear"], 1950, 2025)
    results = {
        "nobel_econ": (rounded(econ), econ_meta),
        "nobel_lit": (rounded(lit), lit_meta),
        "pritzker": (rounded(pritz), pritz_meta),
        "holberg": (rounded(holberg), holberg_meta),
        "kluge": (rounded(kluge), kluge_meta),
        "palme": (rounded(palme), palme_meta),
        "lion": (rounded(lion), lion_meta),
        "bear": (rounded(bear), bear_meta),
    }
    for key, (counts, meta) in results.items():
        total = sum(counts.values())
        years = meta.get("years") or []
        if years:
            missing = [y for y in range(min(years), max(years) + 1) if y not in set(years) and y <= 2025]
            meta = {**meta, "year_span": [min(years), max(years)], "missing_years": missing, "years": len(years)}
        print(f"\n{key} people/films meta={ {k:v for k,v in meta.items() if k!='unknown'} } total={total}")
        print(counts)
        unknown = meta.get("unknown") or []
        if unknown:
            print(" unknown", unknown[:12], "n", len(unknown))


if __name__ == "__main__":
    main()
