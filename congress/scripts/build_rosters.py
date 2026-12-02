#!/usr/bin/env python3
"""Build 119th-Congress rosters for the seven pilot caucuses and match bioguide IDs."""

from __future__ import annotations

import csv
import json
import re
import unicodedata
import urllib.request
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "rosters.json"
UA = {"User-Agent": "congress-caucus-radar/0.1 (research; local scoring)"}

STATE_ABBR = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA",
    "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE", "Florida": "FL", "Georgia": "GA",
    "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA",
    "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD",
    "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS",
    "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH",
    "New Jersey": "NJ", "New Mexico": "NM", "New York": "NY", "North Carolina": "NC",
    "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR", "Pennsylvania": "PA",
    "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD", "Tennessee": "TN",
    "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
    "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY", "District of Columbia": "DC",
    "Puerto Rico": "PR", "Guam": "GU", "Virgin Islands": "VI", "American Samoa": "AS",
    "Northern Mariana Islands": "MP",
}


def fold(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace("’", "'").replace("`", "'")
    text = text.lower()
    text = re.sub(r"\b(rep|sen|del|hon)\b\.?", " ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def last_token(name: str) -> str:
    parts = [part for part in fold(name).split() if part not in {"jr", "sr", "ii", "iii", "iv"}]
    return parts[-1] if parts else ""


def first_token(name: str) -> str:
    parts = fold(name).split()
    return parts[0] if parts else ""


def load_legislators() -> list[dict]:
    rows = []
    with (RAW / "legislators" / "legislators-current.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            rows.append(row)
    return rows


def match_member(people: list[dict], name: str, state: str | None) -> dict | None:
    target_last = last_token(name)
    target_first = first_token(name)
    folded = fold(name)

    def first_ok(person: dict) -> bool:
        official_first = fold(person["first_name"])
        nickname = fold(person.get("nickname") or "")
        full_first = first_token(person["full_name"])
        options = {official_first, nickname, full_first}
        if target_first in options:
            return True
        return len(target_first) >= 3 and any(option.startswith(target_first) for option in options if option)

    exact = [
        p for p in people
        if fold(p["full_name"]) == folded or fold(p.get("nickname") or "") == folded
    ]
    if len(exact) == 1:
        return exact[0]
    by_last = [
        p for p in people
        if last_token(p["full_name"]) == target_last or fold(p["last_name"]) == target_last
    ]
    if len(by_last) == 1:
        return by_last[0]
    if state:
        in_state = [p for p in by_last if p["state"] == state]
        if len(in_state) == 1:
            return in_state[0]
        by_last = in_state or by_last
    by_first = [p for p in by_last if first_ok(p)]
    if len(by_first) == 1:
        return by_first[0]
    return None


def record(person: dict | None, raw_name: str, state: str | None, district: str | None) -> dict:
    if person is None:
        return {
            "name": raw_name,
            "state": state,
            "district": district,
            "bioguide": None,
            "party": None,
            "chamber": None,
            "matched": False,
        }
    chamber = "senate" if person["type"] == "sen" else "house"
    return {
        "name": person["full_name"],
        "listed_as": raw_name,
        "state": person["state"],
        "district": district or person.get("district") or None,
        "bioguide": person["bioguide_id"],
        "party": person["party"],
        "chamber": chamber,
        "matched": True,
    }


def parse_cbc(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    found = []
    for h5 in soup.select("h5"):
        raw = h5.get_text(" ", strip=True)
        if not re.match(r"(Rep\.|Sen\.|Del\.)", raw):
            continue
        code = ""
        p = h5.find_next("p")
        if p:
            code = p.get_text(" ", strip=True)
        match = re.search(r"([DRIL])-([A-Z]{2})(?:-(\d+|AL))?", code)
        state = match.group(2) if match else None
        district = match.group(3) if match and match.group(3) else None
        found.append({"name": raw, "state": state, "district": district})
    return found


def parse_psc(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    found = []
    seen = set()
    for h3 in soup.select("h3"):
        text = h3.get_text(" ", strip=True)
        match = re.search(r"(.+?)\s*\(([A-Z]{2})-(\d+|AL)\)", text)
        if not match:
            continue
        key = fold(match.group(1))
        if key in seen:
            continue
        seen.add(key)
        found.append({"name": match.group(1).strip(), "state": match.group(2), "district": match.group(3)})
    return found


def parse_ndc(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    found = []
    seen = set()
    for section in soup.select("section.leadership__state"):
        header = section.select_one("h2")
        state_name = header.get_text(" ", strip=True) if header else ""
        state = STATE_ABBR.get(state_name)
        for node in section.select("p.leadership__member-name"):
            name = node.get_text(" ", strip=True)
            key = fold(name)
            if not key or key in seen:
                continue
            seen.add(key)
            found.append({"name": name, "state": state, "district": None})
    return found


def parse_equality(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    text = soup.get_text("\n", strip=True)
    found = []
    seen = set()
    for name, state, district in re.findall(r"([A-Z][^()\n]{2,80}?)\s*\(([A-Z]{2})-(\d{2}|AL|00)\)", text):
        name = re.sub(r"^(and|the|chair|co-chairs?|vice chairs?)\s+", "", name.strip(), flags=re.I)
        name = name.strip(" ,;:")
        key = fold(name)
        if key in seen or len(key.split()) < 2:
            continue
        seen.add(key)
        found.append({"name": name, "state": state, "district": district})
    return found


def fetch_labor_wiki() -> list[dict]:
    text = (RAW / "rosters" / "labor_wikipedia.md").read_text(encoding="utf-8")
    found = []
    seen = set()
    for name, state, district in re.findall(r"^-\s+(.+?)\s+\(([A-Z]{2})\s+(\d+|At-[Ll]arge|AL)\)", text, re.M):
        key = fold(name)
        if key in seen:
            continue
        seen.add(key)
        district = "AL" if district.lower().startswith("at") else district
        found.append({"name": name.strip(), "state": state, "district": district})
    return found


def parse_labor(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    found = []
    seen = set()
    for node in soup.select("h3, h2, .member-name, .each-member-data"):
        text = node.get_text(" ", strip=True)
        match = re.search(r"(.+?)\s*\(([A-Z]{2})-(\d+|AL)\)", text)
        if not match:
            continue
        key = fold(match.group(1))
        if key in seen:
            continue
        seen.add(key)
        found.append({"name": match.group(1).strip(), "state": match.group(2), "district": match.group(3)})
    if found:
        return found
    text = soup.get_text("\n", strip=True)
    for name, state, district in re.findall(r"([A-Z][^()\n]{2,80}?)\s*\(([A-Z]{2})-(\d+|AL)\)", text):
        key = fold(name)
        if key in seen or len(key.split()) < 2:
            continue
        seen.add(key)
        found.append({"name": name.strip(), "state": state, "district": district})
    return found


def from_civ(caucus_name: str) -> list[dict]:
    payload = json.loads((RAW / "crosscheck" / "civ_caucus_membership.json").read_text(encoding="utf-8"))
    found = []
    for bioguide, info in payload["members"].items():
        if caucus_name in info["caucuses"]:
            state = (info.get("state") or "")[:2]
            found.append({
                "name": info["name"],
                "state": state or None,
                "district": info.get("district"),
                "bioguide_hint": bioguide,
                "party_hint": info.get("party"),
            })
    return found


def download_labor() -> tuple[str, str]:
    dest = RAW / "rosters" / "labor_members.html"
    if dest.exists() and dest.stat().st_size > 1000:
        return dest.read_text(encoding="utf-8", errors="replace"), "https://laborcaucus.house.gov/about/members"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml",
    }
    urls = [
        "https://laborcaucus.house.gov/about/members",
        "https://laborcaucus.house.gov/members",
    ]
    for url in urls:
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=90) as resp:
                data = resp.read()
            if len(data) > 1000:
                dest.write_bytes(data)
                return data.decode("utf-8", "replace"), url
        except Exception as exc:  # noqa: BLE001
            print("labor fetch failed", url, exc)
    return "", ""


def build(caucus_id: str, source_url: str, quality: str, rows: list[dict], people: list[dict], note: str) -> dict:
    members = []
    for row in rows:
        person = None
        hint = row.get("bioguide_hint")
        if hint:
            person = next((p for p in people if p["bioguide_id"] == hint), None)
        if person is None:
            person = match_member(people, row["name"], row.get("state"))
        members.append(record(person, row["name"], row.get("state"), row.get("district")))
    matched = sum(1 for m in members if m["matched"])
    return {
        "caucus_id": caucus_id,
        "congress": 119,
        "source_url": source_url,
        "quality": quality,
        "note": note,
        "count": len(members),
        "matched": matched,
        "members": members,
    }


def main() -> None:
    people = load_legislators()
    labor_html, labor_url = download_labor()
    labor_rows = parse_labor(labor_html) if labor_html else []
    labor_quality = "official"
    labor_note = "党团官网成员页。"
    if not labor_rows:
        labor_rows = fetch_labor_wiki()
        labor_url = "https://en.wikipedia.org/wiki/Labor_Caucus_(United_States)"
        labor_quality = "secondary"
        labor_note = "官网 /about/members 返回 403。名册用英文维基 2026-12-02 抓到的第 119 届名单（条目写明 127 席），质量低于官网。"
    rosters = [
        build(
            "cbc",
            "https://cbc.house.gov/membership/",
            "official",
            parse_cbc((RAW / "rosters" / "cbc_membership.html").read_text(encoding="utf-8", errors="replace")),
            people,
            "官网成员页。含参议员和无投票权代表。",
        ),
        build(
            "ndc",
            "https://newdemocratcoalition.house.gov/members",
            "official",
            parse_ndc((RAW / "rosters" / "ndc_members.html").read_text(encoding="utf-8", errors="replace")),
            people,
            "官网按州列出的成员。",
        ),
        build(
            "psc",
            "https://problemsolverscaucus.house.gov/about/caucus-members.htm",
            "official",
            parse_psc((RAW / "rosters" / "psc_members.html").read_text(encoding="utf-8", errors="replace")),
            people,
            "官网成员页。",
        ),
        build(
            "equality",
            "https://equality.house.gov/cec-announces-membership-119",
            "official",
            parse_equality((RAW / "rosters" / "equality_119.html").read_text(encoding="utf-8", errors="replace")),
            people,
            "2025-02-10 党团新闻稿，宣布第 119 届 191 名众议员。",
        ),
        build(
            "labor",
            labor_url or "https://laborcaucus.house.gov/about/members",
            labor_quality,
            labor_rows,
            people,
            labor_note,
        ),
        build(
            "rsc",
            "https://congressionaldata.org/presenting-caucus-membership-as-data/",
            "secondary",
            from_civ("Republican Study Committee"),
            people,
            "第 119 届共和党研究委员会不再在官网公布名册。这里用 Congressional Data Coalition 2025-12-10 的整理表：以第 118 届官网名册为底，并用党团新闻稿核对。不是党团官网原件。",
        ),
        build(
            "hfc",
            "https://congressionaldata.org/presenting-caucus-membership-as-data/",
            "secondary",
            from_civ("House Freedom Caucus"),
            people,
            "自由党团长期不公布完整名册，第 119 届众议院行政委员会名单里也没有它。这里用 Congressional Data Coalition 对维基和 Ballotpedia 的交叉整理，质量低于官网名册。",
        ),
    ]
    OUT.write_text(json.dumps({"rosters": rosters}, ensure_ascii=False, indent=2), encoding="utf-8")
    for roster in rosters:
        missed = [m["listed_as"] if "listed_as" in m else m["name"] for m in roster["members"] if not m["matched"]]
        print(f"{roster['caucus_id']}: {roster['matched']}/{roster['count']} {missed[:8]}")


if __name__ == "__main__":
    main()
