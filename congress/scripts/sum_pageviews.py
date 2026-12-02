#!/usr/bin/env python3
"""Sum Wikimedia pageview dumps saved from the REST API."""

from __future__ import annotations

import json
from pathlib import Path

FILES = {
    "cbc": ["868821ad-4ce2-4a70-9426-562800f0fe5f.txt"],
    "ndc": ["064a2281-cdbf-4392-9faa-3cc50da8b0bc.txt"],
    "hfc": ["23057451-3cb5-4ed0-b68a-6cf508484fc4.txt"],
    "rsc": ["9af510c3-6e05-4283-ad2f-625a1e4448f4.txt"],
    "psc": ["dfcec4bc-4848-491d-854e-5861ccb5bc20.txt"],
    "labor": ["377b2cda-4b80-447f-b8ec-983f86a90b36.txt"],
    "equality": [
        "6bddc9bd-32c7-466d-aebf-57b7e33b69e2.txt",
        "78337adc-39a5-4c53-9743-53a96858a355.txt",
    ],
}
SRC = Path(r"C:\Users\25382\.grok\agent-host-daemon\projects\D-03-Tech\agent-tools")
OUT = Path(r"D:\03_工作项目\做视频\congress\data\raw\pageviews")


def load(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    start = text.find("{")
    payload = json.loads(text[start:])
    return payload["items"]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {}
    for caucus_id, names in FILES.items():
        months = {}
        for name in names:
            for item in load(SRC / name):
                # Two titles can cover the same month after a rename. Keep the larger count.
                months[item["timestamp"]] = max(months.get(item["timestamp"], 0), item["views"])
            (OUT / f"{caucus_id}_{name}").write_text((SRC / name).read_text(encoding="utf-8"), encoding="utf-8")
        total = sum(months.values())
        summary[caucus_id] = {"months": len(months), "views": total}
        print(caucus_id, total, "months", len(months))
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
