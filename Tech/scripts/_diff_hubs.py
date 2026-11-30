#!/usr/bin/env python3
"""Diff current science_hubs vs v5.4.4 CSRankings lists (hardcoded from pre-change methodology)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "web" / "data" / "full_60_data.json").read_text(encoding="utf-8"))
fields = {f["slug"]: f for f in data["fields"]}

# Pre-change Top 8 from INSTITUTION_METHODOLOGY_72.md (v5.4.4)
OLD = {
    "ai-ml": ["清华大学 (中)", "CMU 卡内基梅隆大学 (美)", "斯坦福大学 (美)", "MIT 麻省理工学院 (美)", "北京大学 (中)", "加州大学伯克利分校 (美)", "上海交通大学 (中)", "NTU 南洋理工大学 (新)"],
    "cv-graphics": ["浙江大学 (中)", "NTU 南洋理工大学 (新)", "北京大学 (中)", "清华大学 (中)", "CMU 卡内基梅隆大学 (美)", "MIT 麻省理工学院 (美)", "上海交通大学 (中)", "香港中文大学 (中)"],
    "software-systems": ["CMU 卡内基梅隆大学 (美)", "UIUC 伊利诺伊大学 (美)", "MIT 麻省理工学院 (美)", "加州大学伯克利分校 (美)", "密歇根大学 (美)", "ETH 苏黎世联邦理工 (瑞士)", "华盛顿大学 (美)", "斯坦福大学 (美)"],
    "cloud-computing": ["MIT 麻省理工学院 (美)", "CMU 卡内基梅隆大学 (美)", "加州大学伯克利分校 (美)", "UIUC 伊利诺伊大学 (美)", "清华大学 (中)", "上海交通大学 (中)", "普林斯顿大学 (美)", "华盛顿大学 (美)"],
    "industrial-software": ["北京大学 (中)", "清华大学 (中)", "佐治亚理工学院 (美)", "加州大学伯克利分校 (美)", "UIUC 伊利诺伊大学 (美)", "马里兰大学 (美)", "NUS 新加坡国立大学 (新)", "ETH 苏黎世联邦理工 (瑞士)"],
    "hpc": ["UIUC 伊利诺伊大学 (美)", "密歇根大学 (美)", "CMU 卡内基梅隆大学 (美)", "MIT 麻省理工学院 (美)", "ETH 苏黎世联邦理工 (瑞士)", "普林斯顿大学 (美)", "佐治亚理工学院 (美)", "莱斯大学 (美)"],
    "telecom-5g": ["清华大学 (中)", "UIUC 伊利诺伊大学 (美)", "MIT 麻省理工学院 (美)", "普林斯顿大学 (美)", "USC 南加州大学 (美)", "马里兰大学 (美)", "CMU 卡内基梅隆大学 (美)", "香港科技大学 (中)"],
    "cybersecurity": ["佐治亚理工学院 (美)", "CISPA 德国信息安全中心 (德)", "清华大学 (中)", "UIUC 伊利诺伊大学 (美)", "普渡大学 (美)", "浙江大学 (中)", "ETH 苏黎世联邦理工 (瑞士)", "武汉大学 (中)"],
    "robotics": ["MIT 麻省理工学院 (美)", "CMU 卡内基梅隆大学 (美)", "佐治亚理工学院 (美)", "加州大学伯克利分校 (美)", "TUM 慕尼黑工业大学 (德)", "斯坦福大学 (美)", "爱丁堡大学 (英)", "清华大学 (中)"],
}

def short(s: str) -> str:
    return s.replace(" (美)", "").replace(" (中)", "").replace(" (英)", "").replace(" (新)", "").replace(" (德)", "").replace(" (法)", "").replace(" (瑞士)", "").replace(" (加)", "").replace(" (以)", "").replace(" (荷)", "")

changed = 0
unchanged = 0
for f in data["fields"]:
    slug = f["slug"]
    new = f.get("science_hubs") or []
    old = OLD.get(slug)
    if not old:
        continue
    if old == new:
        unchanged += 1
        print(f"UNCHANGED [{f['index']}] {f['name_zh']}")
        continue
    changed += 1
    print(f"\nCHANGED [{f['index']}] {f['name_zh']} ({slug})")
    old_set, new_set = set(old), set(new)
    print("  旧:", " · ".join(short(x) for x in old))
    print("  新:", " · ".join(short(x) for x in new))
    entered = [x for x in new if x not in old_set]
    left = [x for x in old if x not in new_set]
    if entered:
        print("  新进:", " · ".join(short(x) for x in entered))
    if left:
        print("  退出:", " · ".join(short(x) for x in left))
    # rank moves for schools in both
    moves = []
    for name in new:
        if name in old_set:
            o, n = old.index(name) + 1, new.index(name) + 1
            if o != n:
                moves.append(f"{short(name)} {o}→{n}")
    if moves:
        print("  位次:", " · ".join(moves))

print(f"\n# CS tracked: changed={changed} unchanged={unchanged}")
