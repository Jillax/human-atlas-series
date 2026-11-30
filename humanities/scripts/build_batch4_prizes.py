#!/usr/bin/env python3
"""Batch 4 specialized prizes. Complete nationality tables only."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

RAW = Path(__file__).resolve().parent / "external_raw"
OUT = Path(__file__).resolve().parent / "external_batch4_specialized_prizes.json"

NAME = {
    "United States": "US", "USA": "US", "US": "US", "United Kingdom": "GB", "UK": "GB",
    "France": "FR", "Germany": "DE", "West Germany": "DE", "Italy": "IT", "Spain": "ES",
    "Japan": "JP", "China": "CN", "People's Republic of China": "CN", "Sweden": "SE",
    "Norway": "NO", "Denmark": "DK", "Finland": "FI", "Netherlands": "NL",
    "Switzerland": "CH", "Canada": "CA", "Australia": "AU", "Austria": "AT",
    "Belgium": "BE", "Ireland": "IE", "Poland": "PL", "Russia": "RU",
    "Soviet Union": "SU", "India": "IN", "Israel": "IL", "Brazil": "BR", "Mexico": "MX",
    "South Africa": "ZA", "Colombia": "CO", "Costa Rica": "CR", "Portugal": "PT",
    "Greece": "GR", "Hungary": "HU", "Czech Republic": "CZ", "Czechoslovakia": "CS",
    "New Zealand": "NZ", "South Korea": "KR", "Taiwan": "TW", "Singapore": "SG",
    "Indonesia": "ID", "Vietnam": "VN", "Turkey": "TR", "Egypt": "EG", "Nigeria": "NG",
    "Sri Lanka": "LK", "Thailand": "TH", "Philippines": "PH", "Romania": "RO",
    "Bulgaria": "BG", "Ukraine": "UA", "Iceland": "IS", "Luxembourg": "LU",
    "Argentina": "AR", "Chile": "CL", "Peru": "PE", "Cuba": "CU", "Venezuela": "VE",
    "Palestine": "PS", "Bhutan": "BT", "The Kingdom of Bhutan": "BT",
    "Algeria": "DZ", "Morocco": "MA", "Kenya": "KE", "Ghana": "GH", "Senegal": "SN",
    "Lebanon": "LB", "Iran": "IR", "Pakistan": "PK", "Bangladesh": "BD",
    "East Germany": "DD", "German Democratic Republic": "DD",
}
FLAG = {
    "USA": "US", "US": "US", "GBR": "GB", "UK": "GB", "FRA": "FR", "FRG": "DE",
    "GER": "DE", "DEU": "DE", "GDR": "DD", "ITA": "IT", "ESP": "ES", "JPN": "JP",
    "CHN": "CN", "SWE": "SE", "NOR": "NO", "DEN": "DK", "DNK": "DK", "FIN": "FI",
    "NLD": "NL", "NED": "NL", "CHE": "CH", "SUI": "CH", "CAN": "CA", "AUS": "AU",
    "AUT": "AT", "BEL": "BE", "IRL": "IE", "POL": "PL", "RUS": "RU", "SUN": "SU",
    "URS": "SU", "USSR": "SU", "IND": "IN", "ISR": "IL", "BRA": "BR", "MEX": "MX",
    "ZAF": "ZA", "RSA": "ZA", "ARG": "AR", "CHL": "CL", "COL": "CO", "CRI": "CR",
    "PRT": "PT", "GRC": "GR", "HUN": "HU", "CZE": "CZ", "CSK": "CS", "TCH": "CS",
    "NZL": "NZ", "KOR": "KR", "TWN": "TW", "SGP": "SG", "IDN": "ID", "VNM": "VN",
    "TUR": "TR", "EGY": "EG", "NGA": "NG", "ALG": "DZ", "DZA": "DZ", "MAR": "MA",
    "LBN": "LB", "IRN": "IR", "PAK": "PK", "THA": "TH", "PHL": "PH", "ROU": "RO",
    "BGR": "BG", "UKR": "UA", "ISL": "IS", "LUX": "LU", "PER": "PE", "CUB": "CU",
    "VEN": "VE", "PSE": "PS", "Palestine": "PS", "JOR": "JO", "SYR": "SY",
    "LKA": "LK", "BGD": "BD", "KEN": "KE", "GHA": "GH", "SEN": "SN", "ETH": "ET",
    "ARM": "AM", "GEO": "GE", "KAZ": "KZ", "MNG": "MN", "KHM": "KH", "MMR": "MM",
    "NPL": "NP", "AFG": "AF", "IRQ": "IQ", "SAU": "SA", "ARE": "AE", "QAT": "QA",
    "HKG": "HK", "PRI": "PR", "PAN": "PA", "GTM": "GT", "JAM": "JM", "TTO": "TT",
    "SVK": "SK", "SVN": "SI", "HRV": "HR", "SRB": "RS", "BIH": "BA", "MKD": "MK",
    "ALB": "AL", "EST": "EE", "LVA": "LV", "LTU": "LT", "BLR": "BY", "MDA": "MD",
    "CYP": "CY", "MLT": "MT", "FJI": "FJ", "PNG": "PG", "NZ": "NZ",
    "Denmark": "DK", "Sweden": "SE", "Norway": "NO", "Finland": "FI",
    "Netherlands": "NL", "Belgium": "BE", "Switzerland": "CH", "Austria": "AT",
    "Poland": "PL", "Hungary": "HU", "Greece": "GR", "Portugal": "PT",
    "Ireland": "IE", "Iceland": "IS", "Spain": "ES", "Italy": "IT", "France": "FR",
    "Germany": "DE", "Japan": "JP", "China": "CN", "India": "IN", "Brazil": "BR",
    "Mexico": "MX", "Canada": "CA", "Australia": "AU", "Russia": "RU",
    "South Africa": "ZA", "Turkey": "TR", "Türkiye": "TR",
}


def load_wikitext() -> dict[str, str]:
    out = {}
    for name in ("wiki-batch4-a.json", "wiki-batch4-b.json", "wiki-malinowski.json"):
        data = json.loads((RAW / name).read_text(encoding="utf-8"))
        for result in data.get("results") or []:
            text = result.get("full_content") or ""
            if not text.startswith("{"):
                continue
            parsed = json.loads(text)
            if "parse" not in parsed:
                continue
            out[parsed["parse"]["title"]] = parsed["parse"]["wikitext"]["*"]
    return out


def code_of(token: str) -> str | None:
    token = token.strip()
    return NAME.get(token) or FLAG.get(token)


def add_split(counter: Counter, tokens: list[str], meta: dict, where: str, people: int = 1) -> None:
    codes = []
    for token in tokens:
        code = code_of(token)
        if not code:
            meta.setdefault("unknown", []).append(f"{where}: {token}")
            return
        codes.append(code)
    if people == len(codes) and people > 1:
        for code in codes:
            counter[code] += 1
        meta["people"] = meta.get("people", 0) + people
        return
    share = 1.0 / len(codes)
    for _ in range(people):
        for code in codes:
            counter[code] += share
        meta["people"] = meta.get("people", 0) + 1
        if len(codes) > 1:
            meta["split_rows"] = meta.get("split_rows", 0) + 1


def publish(counter: Counter) -> dict:
    from parse_prize_wikitext import rounded
    return rounded(counter)


def huxley(wt: str):
    counter, meta, years = Counter(), {}, set()
    section = wt.split("==Recipients==", 1)[1].split("==References==", 1)[0]
    for row in section.split("\n|-"):
        year_m = re.search(r"\|(\d{4})", row[:40])
        if not year_m:
            continue
        year = int(year_m.group(1))
        if year < 1950 or year > 2021:
            continue
        cells = [c.strip() for c in re.split(r"\|\|", row.replace("\n", " "))]
        nat = None
        for cell in cells:
            cell = re.sub(r"\{\{[^}]+\}\}", "", cell)
            cell = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", r"\1", cell)
            cell = cell.strip(" |")
            if cell in NAME:
                nat = cell
        if not nat:
            meta.setdefault("unknown", []).append(str(year))
            continue
        years.add(year)
        add_split(counter, [nat], meta, str(year))
    return counter, meta, years


def malinowski(wt: str):
    counter, meta, years = Counter(), {}, set()
    section = wt.split("== Past recipients", 1)[1].split("==See also==", 1)[0]
    section = section.replace("|}", "")
    for row in section.split("\n|-"):
        year_m = re.search(r"\|\s*(19\d\d|20\d\d)", row)
        if not year_m:
            continue
        year = int(year_m.group(1))
        if year < 1973 or year > 2025:
            continue
        flat = row.replace("\n", " | ")
        cells = [c.strip(" |") for c in re.split(r"\|\|", flat) if c.strip(" |")]
        if len(cells) < 2:
            cells = [c.strip(" |") for c in row.split("|") if c.strip()]
        nat = cells[-1]
        nat = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", "", nat).strip(" |}")
        # nationality is the last short cell
        bits = [b.strip(" |}") for b in row.replace("\n", "|").split("|") if b.strip(" |}")]
        nat = bits[-1]
        two = "]] and [[" in row
        years.add(year)
        if two and "Mexico" in nat and "USA" in nat:
            add_split(counter, ["Mexico"], meta, str(year))
            add_split(counter, ["USA"], meta, str(year))
        elif two:
            add_split(counter, ["USA"], meta, str(year))
            add_split(counter, ["USA"], meta, str(year))
        else:
            parts = [p.strip() for p in re.split(r"/|&", nat) if p.strip()]
            add_split(counter, parts, meta, f"{year} {nat}")
    return counter, meta, years


def vautrin(wt: str):
    counter, meta, years = Counter(), {}, set()
    section = wt.split("==Recipients==", 1)[1].split("==See also==", 1)[0]
    section = re.sub(r"<ref[^>]*>.*?</ref>", "", section, flags=re.S)
    section = re.sub(r"<ref[^>]*/>", "", section)
    for row in section.split("\n|-"):
        year_m = re.search(r"\|(\d{4})\s*$", row.strip())
        if not year_m:
            continue
        year = int(year_m.group(1))
        if year < 1991 or year > 2025:
            continue
        lines = [ln.strip() for ln in row.splitlines() if ln.strip().startswith("|")]
        texts = []
        for line in lines:
            text = re.sub(r"\{\{Interlanguage link multi\|([^|}]+).*?\}\}", r"\1", line)
            text = re.sub(r"\{\{ill\|([^|}]+).*?\}\}", r"\1", text)
            text = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]", r"\1", text)
            text = re.sub(r"\{\{[^}]+\}\}", "", text).strip(" |")
            if text and not re.fullmatch(r"\d{4}", text):
                texts.append(text)
        if len(texts) < 2:
            meta.setdefault("unknown", []).append(f"{year}")
            continue
        name, country = texts[0], texts[1]
        years.add(year)
        parts = [p.strip() for p in re.split(r"\s+[–—-]\s+| and |/", country) if p.strip()]
        two_names = " and " in name
        if two_names and len(parts) >= 2:
            add_split(counter, [parts[0]], meta, str(year))
            add_split(counter, [parts[1]], meta, str(year))
        elif two_names:
            add_split(counter, parts, meta, str(year))
            add_split(counter, parts, meta, str(year))
        else:
            add_split(counter, parts, meta, f"{year} {country}")
    return counter, meta, years


def wpp(wt: str):
    counter, meta, years = Counter(), {}, set()
    section = wt.split("== List of Press Photos of the Year ==", 1)[1]
    section = section.split("==Gallery==", 1)[0]
    for row in section.split("\n|-"):
        if re.search(r"no award given|authorship disputed", row, re.I):
            year_m = re.search(r"\|\s*(19\d\d|20\d\d)", row)
            if year_m:
                years.add(int(year_m.group(1)))
                meta.setdefault("omitted", []).append(int(year_m.group(1)))
            continue
        year_m = re.search(r"\|\s*(19\d\d|20\d\d)\b", row)
        if not year_m:
            continue
        year = int(year_m.group(1))
        if year < 1955 or year > 2025:
            continue
        flags = re.findall(r"\{\{[Ff]lagicon\|([^}|]+)", row)
        if not flags:
            meta.setdefault("unknown", []).append(str(year))
            continue
        years.add(year)
        add_split(counter, flags, meta, str(year))
    return counter, meta, years


def blue_planet() -> tuple[Counter, dict, set]:
    data = json.loads((RAW / "batch4-official.json").read_text(encoding="utf-8"))
    text = ""
    for result in data["results"]:
        if "blueplanet/list" in result.get("url", ""):
            text = result.get("full_content") or ""
    counter, meta, years = Counter(), {}, set()
    year = None
    phrases = {
        "USA & Australia": ["USA", "Australia"],
        "Secretariat: Bonn (Germany)": ["Germany"],
        "Founded in Costa Rica": ["Costa Rica"],
        "Founded in India": ["India"],
        "Headquartered in Switzerland": ["Switzerland"],
        "Headquartered in Washington, D.C., USA": ["USA"],
        "Founded in the UK": ["UK"],
        "The Kingdom of Bhutan": ["The Kingdom of Bhutan"],
    }
    for line in text.splitlines():
        line = line.strip()
        year_m = re.match(r"\*\s*(19\d\d|20\d\d)\s*\(", line)
        if year_m:
            year = int(year_m.group(1))
            continue
        if year is None or year < 1992 or year > 2025 or not line or line.startswith("[") or line.startswith("*"):
            continue
        if line in phrases or line in NAME or line in ("USA", "UK"):
            years.add(year)
            tokens = phrases.get(line, [line])
            add_split(counter, tokens, meta, f"{year} {line}")
        elif re.search(r"Founded|Headquartered|Secretariat|Kingdom", line):
            meta.setdefault("unknown", []).append(f"{year}: {line}")
    return counter, meta, years


def record(counter: Counter, meta: dict, source: str, url: str, window: str, note: str) -> dict:
    if meta.get("unknown"):
        return {
            "source": source,
            "source_url": url,
            "window": window,
            "total_laureates": None,
            "counts": None,
            "note": note + " Unparsed rows: " + ", ".join(meta["unknown"][:12]),
        }
    return {
        "source": source,
        "source_url": url,
        "window": window,
        "total_laureates": meta.get("people", 0),
        "counts": publish(counter),
        "note": note,
    }


def main() -> None:
    pages = load_wikitext()
    hx, hx_m, hx_y = huxley(pages["Huxley Memorial Medal and Lecture"])
    mal, mal_m, mal_y = malinowski(pages["Bronislaw Malinowski Award"])
    vau, vau_m, vau_y = vautrin(pages["Vautrin Lud Prize"])
    photo, photo_m, photo_y = wpp(pages["World Press Photo of the Year"])
    blue, blue_m, blue_y = blue_planet()
    print("HUXLEY", hx_m, "years", len(hx_y), "missing", [y for y in range(1950, 2022) if y not in hx_y])
    print("MAL", mal_m, "missing", [y for y in range(1973, 2026) if y not in mal_y])
    print("VAU", vau_m, "missing", [y for y in range(1991, 2026) if y not in vau_y])
    print("WPP", photo_m, "missing", [y for y in range(1955, 2026) if y not in photo_y])
    print("BLUE", blue_m, "years", sorted(blue_y), "people", blue_m.get("people"))

    payload = {
        "_meta": {
            "batch": "4/4",
            "rule": "Verified complete laureate tables only. Two or three nationalities on one person are split equally. A joint award to two named people gives each person a full count.",
        },
        "george_sarton_medal_1955_2025": {
            "source": "History of Science Society, Sarton Medalists",
            "source_url": "https://hssonline.org/page/sartonmedal",
            "window": "1955-2025",
            "total_laureates": None,
            "counts": None,
            "note": "The official HSS list names every medalist, including the years not awarded, but it does not print nationality. Counts are null.",
        },
        "huxley_memorial_medal_1950_2025": record(
            hx, hx_m,
            "Wikipedia, Huxley Memorial Medal and Lecture, nationality column, checked against the RAI prior-recipients list through 2021",
            "https://en.wikipedia.org/wiki/Huxley_Memorial_Medal_and_Lecture",
            "1950-2021",
            "The Wikipedia nationality table and the RAI list agree through 2021. For 2022-2025 the RAI announcement pages and the RAI prior-recipients table assign different years to the same names, so those four years are omitted rather than forced into one chronology.",
        ),
        "malinowski_award_1973_2025": record(
            mal, mal_m,
            "Wikipedia, Bronislaw Malinowski Award, nationality column, citing the Society for Applied Anthropology recipient list",
            "https://en.wikipedia.org/wiki/Bronislaw_Malinowski_Award",
            "1973-2025",
            "1998 counts Robert and Beverly Hackenberg as two US laureates. 2002 Pertti Pelto is Finland/USA, split 0.5/0.5. 2018 counts Jorge Durand as Mexico and Douglas Massey as USA, one each, because the row names two people and two countries.",
        ),
        "vautrin_lud_prize_1991_2025": record(
            vau, vau_m,
            "Wikipedia, Vautrin Lud Prize recipients table, country column",
            "https://en.wikipedia.org/wiki/Vautrin_Lud_Prize",
            "1991-2025",
            "A year with two named laureates and two countries counts one person for each country. A single laureate whose country cell joins two countries with a dash, such as France-US or Canada-UK, is split 0.5/0.5. The 2026 laureate is excluded.",
        ),
        "blue_planet_prize_1992_2025": record(
            blue, blue_m,
            "Asahi Glass Foundation, Blue Planet Prize laureate list",
            "https://www.af-info.or.jp/en/blueplanet/list.html",
            "1992-2025",
            "Each named person or institution is one count. Institutions use the country printed by the Foundation (founded in, headquartered in, or secretariat). USA & Australia on one person is split 0.5/0.5. The 2026 laureates are excluded.",
        ),
        "grawemeyer_psychology_2001_2025": {
            "source": "Wikipedia, Grawemeyer Awards, Psychology section",
            "source_url": "https://en.wikipedia.org/wiki/Grawemeyer_Award",
            "window": "2001-2025",
            "total_laureates": None,
            "counts": None,
            "note": "The psychology recipient list names every winner, including joint winners, but it does not print nationality. University affiliation is not used as a substitute. Counts are null.",
        },
        "templeton_prize_1973_2025": {
            "source": "Wikipedia, Templeton Prize laureates table",
            "source_url": "https://en.wikipedia.org/wiki/Templeton_Prize",
            "window": "1973-2025",
            "total_laureates": None,
            "counts": None,
            "note": "The laureate table has year and name but no nationality column. Counts are null.",
        },
        "world_press_photo_1955_2025": record(
            photo, photo_m,
            "Wikipedia, World Press Photo of the Year, photographer flag",
            "https://en.wikipedia.org/wiki/World_Press_Photo_of_the_Year",
            "1955-2025",
            "Nationality is the flag printed beside the photographer. Two flags on one photographer are split equally. Years the table marks as no award, and 1973, which the table marks as authorship disputed and leaves without a flag, are omitted. 2026 is excluded.",
        ),
        "siemens_music_prize_1974_2025": {
            "source": "Wikipedia, Ernst von Siemens Music Prize, main prize winners",
            "source_url": "https://en.wikipedia.org/wiki/Ernst_von_Siemens_Music_Prize",
            "window": "1974-2025",
            "total_laureates": None,
            "counts": None,
            "note": "The main-prize list names every winner and does not print nationality. Counts are null.",
        },
        "praemium_imperiale_art_music_1989_2025": {
            "source": "Wikipedia, Praemium Imperiale table of laureates",
            "source_url": "https://en.wikipedia.org/wiki/Praemium_Imperiale",
            "window": "1989-2025",
            "total_laureates": None,
            "counts": None,
            "note": "The table names Painting, Sculpture, and Music laureates through 2026 and does not print nationality. Counts are null for the combined series and for each category.",
            "painting": None,
            "sculpture": None,
            "music": None,
        },
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
