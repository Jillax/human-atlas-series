# -*- coding: utf-8 -*-
import re
from pathlib import Path

html = Path(r"D:\03_工作项目\做视频\全中国分布1\scripts\parts\_yb_left.htm").read_bytes().decode("gb18030", "replace")
links = re.findall(r"href='([^']+)'[^>]*>([\s\S]*?)</a>", html)
keys = ["原油", "轮胎", "服装", "中成药", "家具", "快递", "港口", "集装箱", "软件", "旅游",
        "棉花", "蔬菜", "水产品", "肉", "茶", "铝", "有色", "橡胶", "化肥", "纱", "布",
        "集成电路", "汽车", "造船", "机器人", "电梯", "原木", "木材", "林", "金融", "保费"]
for href, t in links:
    t = re.sub("<[^>]+>", "", t)
    t = re.sub(r"\s+", "", t)
    if any(k in t for k in keys):
        print(f"{t}\t{href}")
