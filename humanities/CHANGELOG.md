# Changelog · 《人类现代人文社科实力图谱 (1950–2026)》

> 第一部科技史的姊妹篇。本文件遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/) 规范，记录从架构蓝图设计、V2.0 多源复合量化模型构建到视觉打磨的版本迭代历程。

---

## [v0.7.0] - 🚧 进行中 · 8 板块 × 72 领域 (2026-12-02)

- 页面入口改为读取 `web/data/full_72_data.json`。目录是 8 个文明板块 × 9 项，共 72 个领域；结构为片头、72 个领域、全领域总表、综合实力总榜 Top 20 与片尾，合计 76 页。
- 12 个新支柱领域已补开放许可配图，72/72 配图就位。成片、BGM 与对外浏览仍未开放。

## [v0.6.0] - 🚧 进行中 · V2.0 收敛版 60 领域与全量 Wikimedia 配图对齐 (2026-12-01)

- **网站与成片口径统一**：确立以网站现行 **8 大文明板块 × 60 关键领域（V2.0 收敛版）** 为单一主线（[catalog_60_v2.py](file:///d:/03_工作项目/做视频/humanities/scripts/catalog_60_v2.py) + [build_60_v2_data.py](file:///d:/03_工作项目/做视频/humanities/scripts/build_60_v2_data.py) → [full_60_v2_data.json](file:///d:/03_工作项目/做视频/humanities/web/data/full_60_v2_data.json)），前端与压制脚本对齐 64 页结构（片头 + 60 领域 + 全领域总表 + 综合实力总榜 Top 20 + 片尾说明）。
- **Wikimedia Commons 60/60 实景与名作配图对齐**：锁定 16 页标杆配图（5, 7, 10, 14, 15, 19, 20, 26, 33, 34, 37, 42, 46, 49, 54, 55）不动，补齐第 45 页《现代教育学与高等教育研究》配图，并将 7 页自绘示意图及 12 页弱辨识度配图全部替换为 Wikimedia Commons 公有领域/开放许可世界名画、历史档案与原版实验图（含《好政府寓言》《夜晚的科尔布鲁克代尔》《乔弗兰夫人启蒙沙龙》、纳什与奥曼合影、诺加莱斯边境、1913 福特流水线、海牙国际法院开庭现场、NASA 夜间灯光图、斯特鲁普效应原图、阿希从众实验原图、1948《杜威击败杜鲁门》、古腾堡圣经、康定斯基《构成第八号》、1927《大都会》、埃皮达鲁斯古剧场等），实现 60/60 零自绘、零 AI 配图。
- **压制脚本同步**：修正 [render_video.py](file:///d:/03_工作项目/做视频/humanities/scripts/render_video.py) 总页数为 `64`（`len(fields) + 4`），对齐片尾页索引。

## [v0.5.0] - 🚧 进行中 · 96 领域数据已合成 (2026-11-29)

- 目录按 13 个学科族扩至 96 个领域，合成 `web/data/full_96_data.json`。
- 浏览器入口改为读取 96 领域数据；学术地图页为 `web/academic-atlas.html`。
- 全量页面巡检、BGM 与 1080p 成片仍未完成。

## [v0.5.0] - 🚧 进行中 (2026-11-27)

> **迭代目标**：完成 V2.0 多源复合量化模型（OpenAlex + QS 2025 学科排名 + 国际最高荣誉/典范实体）与苏联历史数据校准，输出稳定可用的全量 60 领域数据集。

### 📊 data & ✨ feat
- **V2.0 双轨复合量化模型**：升级 [build_humanities_data.py](file:///d:/03_工作项目/做视频/humanities/scripts/build_humanities_data.py)，按学科特性划分 `empirical`（60/40）、`balanced`（50/50）、`canon`（35/65）三类权重配置，生成 [full_60_data.json](file:///d:/03_工作项目/做视频/humanities/web/data/full_60_data.json)。
- **外部权威数据汇编**：新增 [external_batch1_official_indicators.json](file:///d:/03_工作项目/做视频/humanities/scripts/external_batch1_official_indicators.json)、[external_batch2_prizes.json](file:///d:/03_工作项目/做视频/humanities/scripts/external_batch2_prizes.json)、[external_batch3_qs_top30.json](file:///d:/03_工作项目/做视频/humanities/scripts/external_batch3_qs_top30.json)，配合 [compile_external_batches.py](file:///d:/03_工作项目/做视频/humanities/scripts/compile_external_batches.py) 与 [parse_prize_wikitext.py](file:///d:/03_工作项目/做视频/humanities/scripts/parse_prize_wikitext.py) 清洗诺贝尔奖、普利兹克奖、三大电影节、Berggruen/Holberg/Kluge/Kyoto 等国际荣誉数据。
- **苏联人文社科历史校准**：新增 [fetch_soviet_humanities.py](file:///d:/03_工作项目/做视频/humanities/scripts/fetch_soviet_humanities.py)，生成 [cache_soviet_60.json](file:///d:/03_工作项目/做视频/humanities/web/data/cache_soviet_60.json) 并在 `output/preview_soviet/` 验证预览效果，弥补英文文献索引对 1950–1991 苏联学派的低估。
- **前端与富化同步**：更新 [enrich_01_20.json](file:///d:/03_工作项目/做视频/humanities/scripts/enrich_01_20.json)、[enrich_21_40.json](file:///d:/03_工作项目/做视频/humanities/scripts/enrich_21_40.json)、[enrich_41_60.json](file:///d:/03_工作项目/做视频/humanities/scripts/enrich_41_60.json) 及 [app.js](file:///d:/03_工作项目/做视频/humanities/web/app.js)。

### 📝 待完成 (TODO)
- [ ] 全量 60 领域 Playwright 排版溢出自动化巡检
- [ ] 新古典 / 极简室内乐 BGM 选曲、响度均衡与 30fps 节拍对齐
- [ ] 压制 1080p CRF-14 成片与 B 站封面/简介制作

---

## [v0.4.0] - 2026-11-26

> **里程碑**：完成 OpenAlex 60 领域主题映射与 `preview_v2` → `preview_v4` 多轮视觉版面打磨。

### 📊 data
- 通过 [discover_openalex_topics.py](file:///d:/03_工作项目/做视频/humanities/scripts/discover_openalex_topics.py) 与 [fetch_openalex_60.py](file:///d:/03_工作项目/做视频/humanities/scripts/fetch_openalex_60.py) 完成 60 个人文社科领域 OpenAlex 主题筛选与本地缓存（`web/data/cache_60/`）。
- 新增 [qs_subject_rankings_2025.py](file:///d:/03_工作项目/做视频/humanities/scripts/qs_subject_rankings_2025.py)，接入 QS 2025 学科排名前 30 席位加权计算。

### 🎨 style
- 连续迭代 [index.html](file:///d:/03_工作项目/做视频/humanities/web/index.html)、[styles.css](file:///d:/03_工作项目/做视频/humanities/web/styles.css) 与 [app.js](file:///d:/03_工作项目/做视频/humanities/web/app.js)，依次输出 `output/preview_v2`、`output/preview_v3` 与 `output/preview_v4` 视觉验证截图。

---

## [v0.1.0 – v0.3.0] - 2026-11-26

> **架构与原型期**：确立「博物馆特展画册」视觉美学与 8 大板块 × 60 领域结构。

- **📝 docs**：编写 [DESIGN.md](file:///d:/03_工作项目/做视频/humanities/DESIGN.md)，定义深炭黑 `#11100e` 基底、衬线体混排、8 大古典矿物色板及 63 页（片头 + 60 学科 + 总表 + 片尾）对称结构。
- **✨ feat**：初始化 [catalog_60.py](file:///d:/03_工作项目/做视频/humanities/scripts/catalog_60.py)、[fetch_humanities_photos.py](file:///d:/03_工作项目/做视频/humanities/scripts/fetch_humanities_photos.py) 与 `web/data/demo_data.json`，产出首轮 `output/preview/` 概念样张。
