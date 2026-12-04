# Changelog · 《人类现代科技史实力图谱 (1950–2026)》

> 本文件遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/) 与语义化版本规范，记录第一部视频从 MVP 原型到 `v4.x` B 站成片、再到当前 `v5.0` 扩版迭代的完整历程。

---

## [v5.4.11] - 2026-12-02

- 高校及企业榜的香港、澳门徽标统一显示中国国旗及「中」。高校的机构身份按原有 ROR 记录保存。
- 重渲染第 13、37 页，配乐和全片切点逐包核验一致。

## [v5.4.10] - 2026-12-02

- 第 36 页新增港科大早期飞控项目与大疆创立的 2006 年历史节点，替换原日期不准确的开源飞控条目。
- 重渲染第 36 页。新片段通过解码，其他画面、配乐和全片切点逐包核验一致。

## [v5.4.9] - 2026-12-02

- 72 张领域页以固定 30 fps 时间轴渲染 CSS 与 JavaScript 入场动画。地图下方的统计口径、历史标注和色阶随地图淡入。
- 无人机领域补充 UAV、四旋翼与空中机器人等检索术语，修正香港科技大学缺失机构 ID 的样本归属。萨格勒布大学改用克罗地亚旗图和中文地名。
- 76 页成片通过完整解码和逐页帧比对。积分排行起点为 30:22.067，致谢起点为 30:46.067。

## [v5.4.8] - 2026-12-02

- 重审 72 个领域的题名准入。用连续词组及限定同义表达取代离散关键词匹配，广谱刊物按领域补筛，并补齐代表性不足的专业术语与历史样本。
- 稀土要求矿物或元素与工艺同时出现。氢能、地热、长时储能分支独立采集并计算。榜单采用 ROR 高校单位，清华对应「Tsinghua 清华大学」。
- 重新合成 76 页，逐页帧比对和音视频解码均通过。成片 31:02.267，积分排行从 30:22.067 开始，到 30:46.067 切入致谢。

## [v5.4.7] - 2026-12-02

- 72 页高校榜按 1950–2026 年跨期研究重排。显示英文名或通用缩写、中文名及具体校区，涉中国台湾院校的右侧徽标只显示「中台」。
- 「制作说明与致谢」前新增各国积分排行。72 个领域的综合份额等权累加，列前 20。插页从 30:22.067 起，在 30:46.067 切入致谢。
- 76 页成片以原有曲目延长配乐，插页前的切点沿用原节拍表。成片 1920×1080、30 fps、31:02.267，逐页帧比对及音视频解码通过。

## [v5.4.6] - 2026-11-29

- 72 页左栏院校全部按硬指标重排，标注仍为「代表性重镇」。有独立 OpenAlex 1950–2024 缓存的领域与地图同一口径；精密测量改为 NIST / PTB / NPL / BIPM / **NRC 加拿大**；氢能含大连化物所 / **NRC** / **维多利亚大学**；分析化学改为西北大学 / Caltech / 伯克利 / 大阪大学。应用数学、陶瓷、油气因论文工厂污染改用学科顶刊白名单。
- 节拍切页淡化 0.08s 与已补洞的 Synthwave 母带沿用 v5.4.5。
- 重新渲染 75 页并封装 `release/人类现代科技史实力图谱_1950-2026_1080p_v5.4.6.mp4`。

## [v5.4.5] - 2026-11-29

- 左栏院校改为与地图科学底盘同一硬指标排序（OpenAlex 1950–2024 顶刊顶会机构计数），标注仍为「代表性重镇」。AI 榜为 MIT / 斯坦福 / 伯克利 / CMU / 清华 / **多伦多大学** / 牛津 / 哈佛。网安与机器人因 OpenAlex 主题缓存污染仍用 CSRankings。
- 节拍切页淡化从 0.25s×2 收短到 0.08s，避免 07:07 附近在重拍上叠出半秒黑场。
- 不改时长地补上 BGM 母带在约 17:11 与 27:00 的静音空洞（第 4、7 轨尾奏未裁切）。
- 该版整片渲染被中断，数据口径并入 v5.4.6。

---

## [v5.4.4] - 2026-11-29

- 统一右下角左右两栏前三项的高亮：保留主题色序号与加粗名称，并为国家标签补齐主题色文字和底色。
- 使用当前 72 领域数据、75 页节拍表及既有 Synthwave 母带重新渲染，输出 `release/人类现代科技史实力图谱_1950-2026_1080p_v5.4.4.mp4`。
- 修复 Windows 默认 GBK 编码读取 FFmpeg UTF-8 日志时的解码异常。
- 72 个领域页逐页检查两栏前三项的高亮标记，检查结果与预览图保存在 `output/highlight_v5.4.4/`。

---

## [v5.0.0] - 🚧 压制收尾中 (2026-11-27)

> **迭代目标**：在 V4.2 60 领域全量实算基础上，扩充至 **72 领域 / 75 页（总时长 30:53）**，补齐应用数学、云计算、射频雷达、采矿地质、GNSS 遥感、油气、先进陶瓷与玻璃、精准农业、畜牧养殖、食品科技、水资源等关键赛道。

### ✨ feat / 📊 data
- **领域扩展（60 → 72）**：完成全部新增赛道的 OpenAlex 1950–2024 顶刊与 1950–1991 苏联科学院期刊缓存拉取（`web/data/cache_60/` 新增 `applied-math`、`cloud-computing`、`rf-radar`、`mining-geo`、`gnss-remote-sensing`、`oil-gas`、`ceramics-glass`、`precision-agri`、`livestock-animal`、`water-resources`），同步更新苏联总缓存 [cache_soviet_60.json](file:///d:/03_工作项目/做视频/全球科技/web/data/cache_soviet_60.json)。
- **双轨实算与 KPI 升级**：更新 [build_v4_data.py](file:///d:/03_工作项目/做视频/全球科技/scripts/build_v4_data.py)、[empirical_track_b.py](file:///d:/03_工作项目/做视频/全球科技/scripts/empirical_track_b.py)、[field_kpis_v4.py](file:///d:/03_工作项目/做视频/全球科技/scripts/field_kpis_v4.py) 及全量富化文件（`v4_enrich_*.json` + [v5_enrich_new.json](file:///d:/03_工作项目/做视频/全球科技/scripts/v5_enrich_new.json)）。
- **实拍图集补齐**：通过 [fetch_v5_photos.py](file:///d:/03_工作项目/做视频/全球科技/scripts/fetch_v5_photos.py) 补齐并核验 V5 新增与替换实拍图（含 `crop-science.jpg`、`food-science.jpg` 等），登记至 `web/data/photo_credits.json`。

### 🎨 style & ⚡ perf
- **75 页视觉审计与前端适配**：更新 [app.js](file:///d:/03_工作项目/做视频/全球科技/web/app.js) 与 [styles.css](file:///d:/03_工作项目/做视频/全球科技/web/styles.css)，生成 `output/v4_preview/v5_audit/`（含 `v5_73_summary_72.png` 72 领域总表与 `outro_74.png` 片尾页）完成排版检查。
- **BGM 母带与 75 页节拍重建**：运行 [build_bgm_and_beats.py](file:///d:/03_工作项目/做视频/全球科技/scripts/build_bgm_and_beats.py)，重新生成适配 75 页（`1853.23s` / 约 `30:53`）的 Synthwave 母带 `_bgm_master_synthwave.m4a` 与 [beat_schedule.json](file:///d:/03_工作项目/做视频/全球科技/output/beat_schedule.json)。
- **视频压制管线**：更新 [render_video.py](file:///d:/03_工作项目/做视频/全球科技/scripts/render_video.py)，3 并发无损 PNG 采样与切片压制正在运行中（当前进度约 31–33 / 75 页）。

### 📝 待完成 (TODO)
- [ ] 等待 `render_video.py` 全量 75 页压制与封装完成
- [ ] 将终版 V5.0 成片归档至 `release/` 并更新 [B站投稿简介.md](file:///d:/03_工作项目/做视频/全球科技/release/B站投稿简介.md)（72 领域章节时间轴）

---

## [v4.2.0] - 2026-11-27

> **里程碑**：60 领域全量实算口径审计定稿版，完成苏联历史数据深度校准并输出 `v4.2` 成片。

### 📦 release
- 输出新版成片：[人类现代科技史实力图谱_1950-2026_1080p_v4.2.mp4](file:///d:/03_工作项目/做视频/全球科技/release/人类现代科技史实力图谱_1950-2026_1080p_v4.2.mp4)

### 📊 data & 📝 docs
- **全量实算口径审计表**：发布 [DATA_METHODOLOGY_60.md](file:///d:/03_工作项目/做视频/全球科技/DATA_METHODOLOGY_60.md)，明确 11 个纯科学领域（100% OpenAlex 1950–2024 顶刊实测）与 49 个双轨/产业领域（`empirical_track_b.py` 多支柱权威实测与权重公式）的完整透明口径。
- **苏联历史切片完善**：结合 [fetch_soviet_data.py](file:///d:/03_工作项目/做视频/全球科技/scripts/fetch_soviet_data.py) 对 1950–1991 苏联加盟共和国去重与 24 本苏联科学院旗舰期刊补足（同步产出 [人类现代科技史实力图谱_1950-2026_1080p_v4.1_soviet.mp4](file:///d:/03_工作项目/做视频/全球科技/output/人类现代科技史实力图谱_1950-2026_1080p_v4.1_soviet.mp4) 验证版）。
- **富化数据更新**：迭代 [fields_catalog_v4.py](file:///d:/03_工作项目/做视频/全球科技/scripts/fields_catalog_v4.py)、[build_v4_data.py](file:///d:/03_工作项目/做视频/全球科技/scripts/build_v4_data.py)、[v4_enrich_01_20.json](file:///d:/03_工作项目/做视频/全球科技/scripts/v4_enrich_01_20.json) 与 [v4_enrich_21_40.json](file:///d:/03_工作项目/做视频/全球科技/scripts/v4_enrich_21_40.json)。

---

## [v4.1.0] - 2026-11-26

> **里程碑**：引入苏联历史切片、闭环 GOP 拼接与 KPI 指标细化，输出 `v4.1` 成片。

### 📦 release
- 输出成片：[人类现代科技史实力图谱_1950-2026_1080p_v4.1.mp4](file:///d:/03_工作项目/做视频/全球科技/release/人类现代科技史实力图谱_1950-2026_1080p_v4.1.mp4)

### ✨ feat & ⚡ perf
- **苏联数据管线**：新增 [fetch_soviet_data.py](file:///d:/03_工作项目/做视频/全球科技/scripts/fetch_soviet_data.py)，解决冷战时期英文期刊索引对苏联科研产出的低估问题。
- **闭环 GOP 分段拼接**：新增 [stitch_closed_gop.py](file:///d:/03_工作项目/做视频/全球科技/scripts/stitch_closed_gop.py)，配合 `output/clips_hq` 实现单页补渲后秒级无损重封装。
- **KPI 指标强化**：新增 [field_kpis_v4.py](file:///d:/03_工作项目/做视频/全球科技/scripts/field_kpis_v4.py)，优化 [app.js](file:///d:/03_工作项目/做视频/全球科技/web/app.js) 与 [styles.css](file:///d:/03_工作项目/做视频/全球科技/web/styles.css) 渲染细节。

---

## [v4.0.0] - 2026-11-25

> **里程碑**：首版完整 B 站投稿交付版（25 分 48 秒 · 63 页 · 1080p 30fps CRF-14）。

### 🐛 fix (最高优先级 · 地图合规)
- 替换早期 `Natural Earth (countries-110m.json)` 底图，切换为国家标准国界世界底图 [world-cn-standard.json](file:///d:/03_工作项目/做视频/全球科技/web/vendor/world-cn-standard.json)（完整保留藏南、阿克赛钦、台湾同色及南海十段线）。
- 修复 D3 v7 `geoPath` 球面多边形缠绕方向问题（仅对直接相交裁剪的中国与邻国调用 `orient(poly, sign=-1.0)`，避免跨 180° 经线国家反选涂满海洋）。

### ✨ feat & 🎨 style
- **「一族一色」与格局校验**：在 [fields_catalog_v4.py](file:///d:/03_工作项目/做视频/全球科技/scripts/fields_catalog_v4.py) 与 [build_v4_data.py](file:///d:/03_工作项目/做视频/全球科技/scripts/build_v4_data.py) 中建立 8 大板块单一真相源，并在「中美双雄」格局判定中加入第 3/4 名紧逼度校验。
- **Synthwave 无缝混音与节拍卡点**：[build_bgm_and_beats.py](file:///d:/03_工作项目/做视频/全球科技/scripts/build_bgm_and_beats.py) 对 7 首 Synthwave 音轨执行 `librosa` 能量裁切、`loudnorm` 响度均衡与 2.5s `acrossfade`，生成 63 页 30fps 精确节拍表 [beat_schedule.json](file:///d:/03_工作项目/做视频/全球科技/output/beat_schedule.json)。
- **无损逐帧渲染管线**：[render_video.py](file:///d:/03_工作项目/做视频/全球科技/scripts/render_video.py) 放弃 Playwright 默认录屏，改用 `anim_scale = 12` 慢动作无损 PNG 采样 + H.264 `CRF 14` 压制。

### 📦 release & 📝 docs
- 交付 [B站封面_16x9.png](file:///d:/03_工作项目/做视频/全球科技/release/B站封面_16x9.png)（兼容 4:3 安全区）与 [B站投稿简介.md](file:///d:/03_工作项目/做视频/全球科技/release/B站投稿简介.md)。
- 沉淀全流程避坑指南至根目录 [PROJECT_RETROSPECTIVE.md](file:///d:/03_工作项目/做视频/PROJECT_RETROSPECTIVE.md)。

---

## [v1.0.0 – v3.0.0] - 2026-11-24

> **原型孵化期**：从 MVP 最小验证扩展至 8 大板块 × 60 领域全量数据框架。

- **`v3.0`（内容富化与预览）**：完成 `enrich_01_20.json`、`enrich_21_40.json`、`enrich_41_60.json` 与 `update_beacons_60.py`，产出首批 `output/v4_preview/` 截图快照。
- **`v2.0`（60 领域扩展）**：建立 `fields_catalog_60.py`、`fetch_all_60.py`、`curate_leaders.py` 与 `fetch_wikimedia_photos.py`，完成 60 领域实拍图与代表领军人物/机构梳理。
- **`v1.0`（MVP 原型）**：通过 `fetch_mvp_data.py` 与 `web/data/mvp_data.json` 打通 OpenAlex API + D3.js 世界地图渲染链路。
