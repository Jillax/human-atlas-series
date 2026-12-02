#!/usr/bin/env python3
"""Parse House Administration CMO PDFs into officer registries.

Staff designee lines are counted and discarded. Email addresses are not written.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "cmo"
OUT = ROOT / "data" / "cmo_registry.json"

MEMBER_RE = re.compile(r"^(Rep\.|Sen\.|Del\.)\s+(.+)$")
EMAIL_RE = re.compile(r"[\w.+-]+\s*@\s*[\w.-]+")
PHONE_RE = re.compile(
    r"\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}|\b\d{3}[.-]\d{3}[.-]\d{4}\b|\b\d{3}-\d{4}\b|\bx\s?\d{4,5}\b",
    re.I,
)
ORG_RE = re.compile(
    r"\b(caucus|coalition|committee|task\s*force|taskforce|conference|"
    r"working group|commission|council|roundtable|alliance|partnership|group)\b",
    re.I,
)
BULLET_RE = re.compile(r"^[•·]\s*")
HEADER_RE = re.compile(
    r"congressional member organizations|all members listed|own membership list|"
    r"each staff designee|listed below are officers|^updated\b|^revised\b|"
    r"united states house of representatives|committee on house administration|"
    r"^rodney davis\b|^zoe lofgren\b|^cmo$|chair\(s\)/sponsor|"
    r"^\d+(st|nd|rd|th) congress congressional member$",
    re.I,
)
SOFT_SKIP_RE = re.compile(r"^(date approved|staff contact)\b", re.I)
PILOTS = {
    "rsc": ["republican study committee"],
    "ndc": [
        "new democrat coalition",
        "new democrat coalition caucus",
        "house new democrat coalition",
        "new democrats coalition",
    ],
    "hfc": ["house freedom caucus", "freedom caucus"],
    "labor": ["congressional labor caucus", "labor caucus"],
    "equality": [
        "congressional equality caucus",
        "congressional lgbt equality caucus",
        "lgbt equality caucus",
        "lgbtq equality caucus",
    ],
    "cbc": ["congressional black caucus"],
    "psc": [
        "congressional problem solvers caucus",
        "problem solvers caucus",
        "problems solvers caucus",
    ],
}


def clean_line(line: str) -> str:
    line = line.replace("\u00a0", " ").replace("\u200b", "")
    line = BULLET_RE.sub("", line.strip())
    return re.sub(r"\s+", " ", line).strip(" \t-")


def norm_name(name: str) -> str:
    name = name.lower()
    name = re.sub(r"\([^)]*\)", " ", name)
    name = name.replace("&", " and ")
    name = re.sub(r"[^a-z0-9]+", " ", name)
    name = re.sub(r"\s+", " ", name).strip()
    if name.startswith("the "):
        name = name[4:]
    return name


def is_header(line: str) -> bool:
    if not line or re.fullmatch(r"\d+", line):
        return True
    if EMAIL_RE.search(line) or PHONE_RE.search(line):
        return False
    return bool(HEADER_RE.search(line))


def is_staff(line: str) -> bool:
    if not line:
        return False
    if EMAIL_RE.search(line) or PHONE_RE.search(line):
        return True
    lowered = line.lower()
    if lowered.startswith("chair/co-chair"):
        return True
    # A wrapped staff name, often "First Last," with the email on the next line.
    if "," in line and not ORG_RE.search(line):
        return True
    if not ORG_RE.search(line) and re.fullmatch(
        r"[A-Z][a-z]+(?:\s+[A-Z]\.?)?(?:\s+[A-Z][a-z]+){1,3}",
        line,
    ):
        return True
    return False


def officers_from_chair_line(line: str) -> list[dict] | None:
    """Return officers when a line starts with Chair and embeds Rep./Sen. names.

    A bare 'Chair/Co-Chair(s)' label returns an empty list so it is not a title.
    """
    if not re.match(r"^chairs?\b", line, re.I) and not line.lower().startswith("chair/"):
        return None
    found = []
    for prefix, rest in re.findall(r"(Rep\.|Sen\.|Del\.)\s+([^;]+)", line):
        officer = officer_from(f"{prefix} {rest}")
        if officer:
            found.append(officer)
    return found


def officer_from(line: str) -> dict | None:
    match = MEMBER_RE.match(line)
    if not match:
        return None
    prefix, rest = match.group(1), match.group(2)
    rest = re.sub(r"\([^)]*\)", " ", rest)
    rest = EMAIL_RE.sub(" ", rest)
    rest = PHONE_RE.sub(" ", rest)
    rest = re.sub(r"\s+", " ", rest).strip(" ,;-")
    if not rest:
        return None
    return {"prefix": prefix, "name": rest}


def parse_text(text: str) -> list[dict]:
    caucuses: list[dict] = []
    current: dict | None = None
    buffer: list[str] = []

    def flush_title() -> None:
        nonlocal current, buffer
        title = norm_join(buffer)
        buffer = []
        if not title or is_header(title) or not ORG_RE.search(title):
            return
        if "organizations (cmos)" in title.lower() or title.lower().startswith("organizations "):
            return
        current = {"name": title, "officers": [], "staff_designee_count": 0}
        caucuses.append(current)

    for raw in text.splitlines():
        line = clean_line(raw)
        if not line or SOFT_SKIP_RE.match(line):
            continue
        if is_header(line):
            buffer = []
            continue
        embedded = officers_from_chair_line(line)
        if embedded is not None:
            if buffer:
                flush_title()
            if current is not None:
                current["officers"].extend(embedded)
            continue
        if is_staff(line):
            if buffer:
                flush_title()
            if current is not None and (EMAIL_RE.search(line) or PHONE_RE.search(line)):
                current["staff_designee_count"] += 1
            continue
        pieces = re.split(r"\s*;\s*(?=(?:Rep\.|Sen\.|Del\.))", line)
        officers = [officer_from(piece.strip()) for piece in pieces]
        officers = [item for item in officers if item]
        if officers and pieces[0].strip().startswith(("Rep.", "Sen.", "Del.")):
            if buffer:
                flush_title()
            if current is None:
                continue
            current["officers"].extend(officers)
            continue
        buffer.append(line)
    if buffer and current is None:
        flush_title()
    return [item for item in caucuses if item["name"]]


def norm_join(parts: list[str]) -> str:
    title = re.sub(r"\s+", " ", " ".join(parts)).strip()
    title = re.sub(r"\s+,", ",", title)
    return title


def main() -> None:
    congresses = []
    pdfs = sorted(RAW.glob("cmo_*.pdf"), key=lambda p: int(p.stem.split("_")[1]))
    if not pdfs:
        raise SystemExit("No CMO PDFs in data/raw/cmo. Run fetch_cmo_lists.py before parsing.")
    for path in pdfs:
        congress = int(path.stem.split("_")[1])
        doc = fitz.open(path)
        try:
            text = "\n".join(page.get_text("text") for page in doc)
        finally:
            doc.close()
        parsed = parse_text(text)
        # Drop the document title if the parser kept it.
        parsed = [row for row in parsed if "congressional member organization" not in norm_name(row["name"])]
        congresses.append(
            {
                "congress": congress,
                "source_pdf": path.name,
                "caucus_count": len(parsed),
                "caucuses": parsed,
            }
        )
        print(f"{congress}: {len(parsed)} caucuses")

    pilots = []
    for row in congresses:
        found = {}
        for key, needles in PILOTS.items():
            allowed = list(needles)
            if key == "hfc" and row["congress"] < 114:
                allowed = ["house freedom caucus"]
            hits = [c for c in row["caucuses"] if norm_name(c["name"]) in allowed]
            found[key] = [
                {"name": hit["name"], "officers": [o["name"] for o in hit["officers"]]}
                for hit in hits
            ]
        pilots.append({"congress": row["congress"], "exact": found})

    freedom_like = []
    for row in congresses:
        names = [
            c["name"]
            for c in row["caucuses"]
            if "freedom" in norm_name(c["name"]) or "study committee" in norm_name(c["name"])
        ]
        freedom_like.append({"congress": row["congress"], "names": names})

    payload = {
        "source": "https://cha.house.gov/congressional-member-and-staff-organizations",
        "note": "Officers only. Staff names and emails from the PDFs are not stored.",
        "congresses": congresses,
        "pilot_exact_matches": pilots,
        "freedom_and_study_names": freedom_like,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# 试点党团在官方 CMO 名单里的登记",
        "",
        "只表示该届公开名单里有没有同名组织，不表示成员名册。自由党团在第 119 届名单（2026-10-26）里没有 House Freedom Caucus 或 Freedom Caucus。第 111 届的 The Freedom Caucus 早于 2015 年建团，不计入。",
        "",
    ]
    for row in pilots:
        flags = []
        for key in ("rsc", "ndc", "hfc", "labor", "equality", "cbc", "psc"):
            flags.append(f"{key}={'yes' if row['exact'][key] else 'no'}")
        lines.append(f"- 第 {row['congress']} 届：" + "，".join(flags))
    presence = ROOT / "data" / "cmo_pilot_presence.md"
    presence.write_text("\n".join(lines) + "\n", encoding="utf-8")
    # The source PDFs list staff emails. Keep the parsed officers and the URL manifest, not the PDFs.
    for path in RAW.glob("cmo_*.pdf"):
        path.unlink()
    index = RAW / "_index.html"
    if index.exists():
        index.unlink()
    print("wrote", OUT)


if __name__ == "__main__":
    main()
