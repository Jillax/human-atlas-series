# 人类图谱系列 · 数据可视化纪录片自动生产引擎

> **在线交互网页馆**：[https://jillax.github.io/human-atlas-series/](https://jillax.github.io/human-atlas-series/)  
> 一套基于 **HTML + CSS + D3.js + Python + Playwright + FFmpeg** 的 1920×1080 数据可视化纪录片生产流水线，涵盖数据抓取与多源量化建模、国家标准合规底图渲染、无损慢动作 PNG 采样及 30fps 节拍对齐压制。

---

## 项目总览

| 序号 | 项目 | 目录 | 当前版本 | 状态 | 在线网页 |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **01** | **《人类现代科技史实力图谱 (1950–2026)》** | [`全球科技/`](全球科技/) | `v5.1.0` | ✅ 已完工 | [点击进入 75 页交互图谱](https://jillax.github.io/human-atlas-series/tech/) |
| **02** | **《人类现代人文社科实力图谱 (1950–2026)》** | [`humanities/`](humanities/) | `v0.5.0-dev` | 🚧 施工中 | 敬请期待 |
| **03** | **《中国各产业版图分布图谱》** | [`全中国分布1/`](全中国分布1/) | `v0.4.0-dev` | 🚧 施工中 | 敬请期待 |

> 完整迭代记录见根目录 [CHANGELOG.md](CHANGELOG.md) 以及各子项目的 `CHANGELOG.md`。

---

## 仓库结构

```text
├── 全球科技/                  # 第一部：人类现代科技史实力图谱 (1950–2026)
│   ├── web/                   # 1920×1080 前端渲染引擎（D3.js + 国家标准底图 + 72 领域数据）
│   ├── scripts/               # OpenAlex 抓取、双轨实力合成、BGM 混音与无损视频压制脚本
│   ├── release/               # B 站封面与投稿简介（成片 MP4 因体积较大不纳入 Git）
│   └── CHANGELOG.md
├── humanities/                # 第二部：人类现代人文社科实力图谱 (1950–2026)
│   ├── web/                   # 「博物馆特展画册」视觉引擎与 60 学科数据
│   ├── scripts/               # OpenAlex + QS 2025 + 国际荣誉 + 苏联校准脚本
│   ├── DESIGN.md              # 视觉美学与结构设计规范
│   └── CHANGELOG.md
├── 全中国分布1/               # 第三部：中国各产业版图分布图谱
│   ├── web/                   # 中国 34 省级行政区合规底图与 60 产业前端引擎
│   ├── scripts/               # 年鉴实据核验、份额归一化与配图清洗脚本
│   └── CHANGELOG.md
├── site/                      # 系列网页馆门户首页（GitHub Pages 自动部署）
├── .github/workflows/         # GitHub Actions 自动构建并发布至 GitHub Pages
├── CHANGELOG.md               # 全系列版本迭代总览
├── PROJECT_RETROSPECTIVE.md   # 全流程实战复盘与避坑指南
└── LICENSE                    # MIT License
```

---

## 本地运行与预览

以第一部《人类现代科技史实力图谱》为例：

```powershell
# 1. 本地浏览器交互预览（方向键 ← → 翻页，Space 自动播放，H 键隐藏控制栏）
python -m http.server 8765 --bind 127.0.0.1 --directory 全球科技/web
# 浏览器访问 http://127.0.0.1:8765/index.html?slide=0
```

重新合成数据或压制 1080p 视频（需安装 Python、Playwright、FFmpeg）：

```powershell
# 2. 重新合成 72 领域双轨数据
python 全球科技/scripts/build_v4_data.py

# 3. 无损 PNG 采样 -> H.264 CRF-14 1080p 成片压制（需自备 bgm/ 音轨）
python 全球科技/scripts/render_video.py --beat-schedule 全球科技/output/beat_schedule.json --output 全球科技/output/out.mp4 --force --workers 3
```

---

## 开源说明与免责声明

- 本仓库开源全部前端渲染引擎、数据处理与量化建模脚本、以及整理后的 JSON 数据集（`MIT License`）。
- 音视频成片（`.mp4`）与背景音乐母带（`.flac` / `.mp3` / `.m4a`）因版权及文件体积原因未包含在仓库中。
- 地图底图严格遵循国家测绘标准，完整保留藏南、阿克赛钦、台湾同色及南海十段线。
