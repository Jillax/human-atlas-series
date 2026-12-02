import json
from collections import Counter
from pathlib import Path

rosters = json.loads(Path("data/rosters.json").read_text(encoding="utf-8"))["rosters"]
board = json.loads(Path("data/board.json").read_text(encoding="utf-8"))
ids = [row["caucus_id"] for row in board["top30"]] + [row["caucus_id"] for row in board["dropped"]]
by = {row["caucus_id"]: row for row in rosters}
for caucus_id in ids:
    row = by[caucus_id]
    parties = Counter(member.get("party") or "?" for member in row["members"] if member.get("bioguide"))
    house = [m for m in row["members"] if m.get("bioguide") and m.get("chamber") == "house"]
    senate = [m for m in row["members"] if m.get("bioguide") and m.get("chamber") == "senate"]
    print(f"{caucus_id:14} H{len(house):3} S{len(senate):3} {dict(parties)} {row.get('zh')}")
