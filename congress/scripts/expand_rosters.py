#!/usr/bin/env python3
"""Add public rosters beyond the original seven so a Top 30 can be scored."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from build_rosters import load_legislators, match_member, record

ROOT = Path(__file__).resolve().parents[1]
DUMPS = Path(r"C:\Users\25382\.grok\agent-host-daemon\projects\D-03-Tech\agent-tools")
NONVOTING = {"DC", "PR", "VI", "GU", "AS", "MP"}

WIKI = {
    "cpc": {
        "zh": "国会进步党团",
        "en": "Congressional Progressive Caucus",
        "file": "07f874f2-7627-449e-8361-350a63276954.txt",
        "source": "https://en.wikipedia.org/wiki/Congressional_Progressive_Caucus",
        "prefer_civ": True,
    },
    "bluedog": {
        "zh": "蓝狗联盟",
        "en": "Blue Dog Coalition",
        "file": "c26d8466-c6d7-49b3-833c-2f9fad1ca7ef.txt",
        "source": "https://en.wikipedia.org/wiki/Blue_Dog_Coalition",
        "prefer_civ": True,
    },
    "rgg": {
        "zh": "共和党治理小组",
        "en": "Republican Governance Group",
        "file": "79e85347-871d-407e-b82b-6c0d48a65d55.txt",
        "source": "https://en.wikipedia.org/wiki/Republican_Governance_Group",
        "prefer_civ": True,
    },
    "hconf": {
        "zh": "国会西裔共和党会议",
        "en": "Congressional Hispanic Conference",
        "file": "229d7a7d-452c-419f-b139-8a5187a796c7.txt",
        "source": "https://en.wikipedia.org/wiki/Congressional_Hispanic_Conference",
    },
    "taiwan": {
        "zh": "国会台湾连线",
        "en": "Congressional Taiwan Caucus",
        "file": "ea746d69-6232-478d-a1a8-d5a208c25b2a.txt",
        "source": "https://en.wikipedia.org/wiki/Congressional_Taiwan_Caucus",
    },
    "climate": {
        "zh": "气候解决方案党团",
        "en": "Climate Solutions Caucus",
        "file": "99e821b5-21bb-4c73-993e-53893866f161.txt",
        "source": "https://en.wikipedia.org/wiki/Climate_Solutions_Caucus",
    },
    "chc": {
        "zh": "国会西裔党团",
        "en": "Congressional Hispanic Caucus",
        "file": "b890c4f4-607b-419f-9526-73a03b7760e3.txt",
        "source": "https://en.wikipedia.org/wiki/Congressional_Hispanic_Caucus",
    },
    "capac": {
        "zh": "国会亚太裔党团",
        "en": "Congressional Asian Pacific American Caucus",
        "file": "3980adba-e586-4e13-9673-244373205ba5.txt",
        "source": "https://en.wikipedia.org/wiki/Congressional_Asian_Pacific_American_Caucus",
    },
    "steel": {
        "zh": "国会钢铁党团",
        "en": "Congressional Steel Caucus",
        "file": "104326ad-26bf-4e11-a96a-e645cba5d827.txt",
        "source": "https://en.wikipedia.org/wiki/Congressional_Steel_Caucus",
    },
    "liberty": {
        "zh": "自由意志党团",
        "en": "Liberty Caucus",
        "file": "0fc311c6-c3db-4b34-9e2d-1016729a59b2.txt",
        "source": "https://en.wikipedia.org/wiki/Liberty_Caucus",
    },
    "blockchain": {
        "zh": "国会区块链党团",
        "en": "Congressional Blockchain Caucus",
        "file": "74a99a7a-99c3-4fad-9fcd-0cf8c76dfe91.txt",
        "source": "https://en.wikipedia.org/wiki/Congressional_Blockchain_Caucus",
    },
    "nextgen": {
        "zh": "国会下一代急救党团",
        "en": "Congressional NextGen 9-1-1 Caucus",
        "file": "a50f01cd-74bd-47d0-a7cb-7b6caa54af00.txt",
        "source": "https://en.wikipedia.org/wiki/Congressional_NextGen_9-1-1_Caucus",
    },
    "freethought": {
        "zh": "国会自由思想党团",
        "en": "Congressional Freethought Caucus",
        "file": "cc8e82a3-5127-49f1-9fd0-bf357ca10c69.txt",
        "source": "https://en.wikipedia.org/wiki/Congressional_Freethought_Caucus",
    },
    "arts": {
        "zh": "国会艺术党团",
        "en": "Congressional Arts Caucus",
        "file": "8af02660-6fa6-43b2-a2c8-134993a21d3d.txt",
        "source": "https://en.wikipedia.org/wiki/Congressional_Arts_Caucus",
    },
    "baltic": {
        "zh": "众议院波罗的海党团",
        "en": "House Baltic Caucus",
        "file": "6ececc5f-e4d5-4666-bca0-dac8986b3c0d.txt",
        "source": "https://en.wikipedia.org/wiki/House_Baltic_Caucus",
    },
    "constitution": {
        "zh": "国会宪法党团",
        "en": "Congressional Constitution Caucus",
        "file": "4801c1cc-8a59-44fd-8eae-99f6e0661cc8.txt",
        "source": "https://en.wikipedia.org/wiki/Congressional_Constitution_Caucus",
    },
    "japan": {
        "zh": "美日议员连线",
        "en": "U.S.-Japan Caucus",
        "file": "e0fbd0a9-db59-418b-b440-61cee7139041.txt",
        "source": "https://en.wikipedia.org/wiki/U.S.%E2%80%93Japan_Caucus",
    },
    "ohio": {
        "zh": "俄亥俄河流域党团",
        "en": "Ohio River Basin Congressional Caucus",
        "file": "7851ad4c-3606-4ee0-a4dd-1c5dbbee171a.txt",
        "source": "https://en.wikipedia.org/wiki/Ohio_River_Basin_Congressional_Caucus",
    },
    "conservation": {
        "zh": "国会国际保育党团",
        "en": "International Conservation Caucus",
        "file": "0b2b71e7-14e0-486a-a583-91e26b18e910.txt",
        "source": "https://en.wikipedia.org/wiki/United_States_Congressional_International_Conservation_Caucus",
    },
    "jewish": {
        "zh": "国会犹太裔党团",
        "en": "Congressional Jewish Caucus",
        "file": "846545ad-8c28-4863-8285-338dedea86b4.txt",
        "source": "https://en.wikipedia.org/wiki/Congressional_Jewish_Caucus",
    },
    "staiwan": {
        "zh": "参议院台湾连线",
        "en": "Senate Taiwan Caucus",
        "file": "15906c00-9006-49af-a227-0972c27c9c52.txt",
        "source": "https://en.wikipedia.org/wiki/Senate_Taiwan_Caucus",
    },
    "gaming": {
        "zh": "国会博彩党团",
        "en": "Congressional Gaming Caucus",
        "file": "6645155f-c914-415d-9c8b-6a1c12643f2d.txt",
        "source": "https://en.wikipedia.org/wiki/Congressional_Gaming_Caucus",
    },
    "arts": {
        "zh": "国会艺术党团",
        "en": "Congressional Arts Caucus",
        "file": "8af02660-6fa6-43b2-a2c8-134993a21d3d.txt",
        "source": "https://en.wikipedia.org/wiki/Congressional_Arts_Caucus",
    },
    "baltic": {
        "zh": "众议院波罗的海党团",
        "en": "House Baltic Caucus",
        "file": "6ececc5f-e4d5-4666-bca0-dac8986b3c0d.txt",
        "source": "https://en.wikipedia.org/wiki/House_Baltic_Caucus",
    },
}

CIV = {
    "Congressional Progressive Caucus": "cpc",
    "Republican Main Street Caucus": "mainstreet",
    "Republican Governance Group": "rgg",
    "Blue Dog Coalition": "bluedog",
}

META = {
    "mainstreet": ("共和党主街党团", "Republican Main Street Caucus", "https://congressionaldata.org/presenting-caucus-membership-as-data/"),
    "cpc": ("国会进步党团", "Congressional Progressive Caucus", "https://congressionaldata.org/presenting-caucus-membership-as-data/"),
    "rgg": ("共和党治理小组", "Republican Governance Group", "https://congressionaldata.org/presenting-caucus-membership-as-data/"),
    "bluedog": ("蓝狗联盟", "Blue Dog Coalition", "https://congressionaldata.org/presenting-caucus-membership-as-data/"),
    "dwc": ("民主党女性党团", "Democratic Women's Caucus", "https://en.wikipedia.org/wiki/Democratic_Women%27s_Caucus"),
    "ccwi": ("国会女性议题党团", "Congressional Caucus for Women's Issues", "https://en.wikipedia.org/wiki/Congressional_Caucus_for_Women%27s_Issues"),
}


def parse_wiki_names(text: str) -> list[dict]:
    found = []
    seen = set()

    def add(name: str, state: str | None, district: str | None) -> None:
        name = re.sub(r"^(Representative|Senator|Rep\.|Sen\.)\s+", "", name, flags=re.I)
        name = re.sub(r"\s+\([DRI]\)\s*$", "", name)
        name = re.sub(r"\s+", " ", name).strip(" *")
        name = re.sub(r"\[[^\]]*\]", "", name)
        name = re.sub(r"\([^)]*chair[^)]*\)", "", name, flags=re.I)
        name = re.sub(
            r"^(?:chair|deputy chair|vice chair(?: of [^:]+)?|whip|freshman representative)\s*:\s*",
            "",
            name,
            flags=re.I,
        ).strip(" -")
        if not name or len(name.split()) < 2:
            return
        if any(word in name.lower() for word in ("representative-elect", "vacant")):
            return
        key = name.lower()
        if key in seen:
            return
        seen.add(key)
        found.append({"name": name, "state": state, "district": district})

    for raw_line in text.splitlines():
        line = re.sub(r"\(([A-Z]{2})[-\u2010\u2011\u2013]\s*(\d+|AL)\)", r"(\1-\2)", raw_line)
        cleaned = line.strip().replace("\u2011", "-").replace("\u2010", "-").replace("\u2013", "-")
        if "Representative-elect" in line or "representative-elect" in line:
            continue
        role_name = re.search(
            r"^-\s+(?:Senator|Representative)\s+(.+?)\s+\([DRI]\)\s+\((?:([A-Z]{2})-(\d+|AL)|([A-Za-z .]+))\)",
            line.strip(),
        )
        if role_name:
            state = role_name.group(2) or role_name.group(4)
            add(role_name.group(1), state if state and len(state) == 2 else None, role_name.group(3))
            continue
        bullet = re.search(
            r"(?:Rep\.|Senator|Sen\.)\s+(.+?)\s+\(([DRI])\)?\s*(?:\(([A-Z]{2})-(\d+|AL)\))?",
            line,
        )
        if bullet and line.strip().startswith(("-", "Rep", "Sen")):
            state = bullet.group(3)
            district = bullet.group(4)
            add(bullet.group(1), state, district)
            continue
        district_party = re.search(
            r"^-\s+(.+?)\s+\([DRI]-\s*([A-Z]{2})(?:-\s*(\d+|AL))?\)",
            cleaned,
        )
        if district_party:
            add(district_party.group(1), district_party.group(2), district_party.group(3))
            continue
        simple = re.search(
            r"^-\s+(?:Rep\.\s+|Senator\s+|Sen\.\s+)?(.+?)\s+\(([A-Z]{2})-(\d+|AL)\)",
            line.strip(),
        )
        if simple:
            add(simple.group(1), simple.group(2), simple.group(3))
            continue
        role_name = re.search(
            r"^-\s+(?:Senator|Representative)\s+(.+?)\s+\([DRI]\)\s+\((?:([A-Z]{2})-(\d+|AL)|([A-Za-z .]+))\)",
            line.strip(),
        )
        if role_name:
            state = role_name.group(2) or role_name.group(4)
            add(role_name.group(1), state if state and len(state) == 2 else None, role_name.group(3))
            continue
        party_state = re.search(
            r"^-\s+(?:Congress(?:man|woman)\s+)?(.+?)\s+\([DRI]-([A-Z]{2})\)",
            cleaned,
        )
        if party_state:
            add(party_state.group(1), party_state.group(2), None)
            continue
        full_state = re.search(r"^-\s+(.+?)\s+\([DRI]-[A-Za-z .]+\)", cleaned)
        if full_state:
            add(full_state.group(1), None, None)
            continue
        of_state = re.search(r"^-\s+(.+?)\s+of\s+[A-Z]", line.strip())
        if of_state:
            add(of_state.group(1), None, None)
            continue
        named = re.match(
            r"\|\s*([^|]{3,80}?)\s*\|\s*(Republican|Democratic|Independent)\s*\|\s*([A-Za-z .']+)'s\s+(\d+|at-large)",
            line.strip(),
            re.I,
        )
        if named:
            add(named.group(1), None, None)
        table = re.search(r"\|\s*([A-Z]{2}-\d+)\s*\|\s*[^|\n]+\|\s*([^|\n]+)", line)
        if table:
            state = table.group(1).split("-")[0]
            district = table.group(1).split("-")[1]
            add(table.group(2), state, district)
    return found


def from_civ(people: list[dict]) -> dict[str, dict]:
    payload = json.loads((ROOT / "data" / "raw" / "crosscheck" / "civ_caucus_membership.json").read_text(encoding="utf-8"))
    grouped: dict[str, list] = {caucus_id: [] for caucus_id in CIV.values()}
    for bioguide, info in payload["members"].items():
        for name in info["caucuses"]:
            caucus_id = CIV.get(name)
            if not caucus_id:
                continue
            person = next((row for row in people if row["bioguide_id"] == bioguide), None)
            grouped[caucus_id].append(record(person, info["name"], (info.get("state") or "")[:2] or None, info.get("district")))
    rosters = {}
    for caucus_id, members in grouped.items():
        zh, en, source = META[caucus_id]
        matched = [m for m in members if m["matched"]]
        rosters[caucus_id] = {
            "caucus_id": caucus_id,
            "zh": zh,
            "en": en,
            "congress": 119,
            "source_url": source,
            "quality": "secondary",
            "note": "Congressional Data Coalition 整理的第 119 届名册，成员带 bioguide。",
            "count": len(members),
            "matched": len(matched),
            "members": members,
        }
    return rosters


def democratic_women(people: list[dict]) -> dict:
    members = []
    for person in people:
        if person["type"] != "rep" or person["gender"] != "F" or person["party"] != "Democrat":
            continue
        if person["state"] in NONVOTING:
            continue
        members.append(record(person, person["full_name"], person["state"], person.get("district")))
    zh, en, source = META["dwc"]
    return {
        "caucus_id": "dwc",
        "zh": zh,
        "en": en,
        "congress": 119,
        "source_url": source,
        "quality": "derived",
        "note": "维基条目写明该党团是众议院民主党女议员。名册由现任议员的党籍和性别推出，不含无投票权代表。",
        "count": len(members),
        "matched": len(members),
        "members": members,
    }


def from_wiki(people: list[dict], caucus_id: str, meta: dict) -> dict | None:
    text = (DUMPS / meta["file"]).read_text(encoding="utf-8", errors="replace")
    rows = parse_wiki_names(text)
    if len(rows) < 5:
        return None
    members = [record(match_member(people, row["name"], row.get("state")), row["name"], row.get("state"), row.get("district")) for row in rows]
    matched = [m for m in members if m["matched"]]
    return {
        "caucus_id": caucus_id,
        "zh": meta["zh"],
        "en": meta["en"],
        "congress": 119,
        "source_url": meta["source"],
        "quality": "secondary",
        "note": "英文维基公开成员表。对不上现任 bioguide 的人不进分数。",
        "count": len(members),
        "matched": len(matched),
        "members": members,
    }


def main() -> None:
    people = load_legislators()
    current = json.loads((ROOT / "data" / "rosters.json").read_text(encoding="utf-8"))
    rosters = {row["caucus_id"]: row for row in current["rosters"]}
    labels = {
        "psc": ("问题解决者党团", "Problem Solvers Caucus"),
        "labor": ("国会劳工党团", "Congressional Labor Caucus"),
        "ndc": ("新民主党联盟", "New Democrat Coalition"),
        "cbc": ("国会非裔党团", "Congressional Black Caucus"),
        "equality": ("国会平等党团", "Congressional Equality Caucus"),
        "rsc": ("共和党研究委员会", "Republican Study Committee"),
        "hfc": ("众议院自由党团", "House Freedom Caucus"),
    }
    for row in rosters.values():
        if row["caucus_id"] in labels:
            zh, en = labels[row["caucus_id"]]
            row["zh"] = zh
            row["en"] = en

    extra = from_civ(people)
    extra["dwc"] = democratic_women(people)
    women = []
    for person in people:
        if person["type"] != "rep" or person["gender"] != "F" or person["state"] in NONVOTING:
            continue
        women.append(record(person, person["full_name"], person["state"], person.get("district")))
    zh, en, source = META["ccwi"]
    extra["ccwi"] = {
        "caucus_id": "ccwi",
        "zh": zh,
        "en": en,
        "congress": 119,
        "source_url": source,
        "quality": "derived",
        "note": "维基写明自第 107 届起，众议院女议员默认是成员，除非本人退出。名册按现任女众议员推出。",
        "count": len(women),
        "matched": len(women),
        "members": women,
    }
    for caucus_id, meta in WIKI.items():
        if meta.get("prefer_civ") and caucus_id in extra and extra[caucus_id]["matched"] >= 5:
            continue
        parsed = from_wiki(people, caucus_id, meta)
        if parsed and parsed["matched"] >= 5:
            extra[caucus_id] = parsed
    rosters.update(extra)
    payload = {"rosters": list(rosters.values())}
    (ROOT / "data" / "rosters.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    for row in payload["rosters"]:
        print(f"{row['caucus_id']:12} {row['matched']:3}/{row['count']:<3} {row['zh']}")
    print("caucuses", len(payload["rosters"]))


if __name__ == "__main__":
    main()
