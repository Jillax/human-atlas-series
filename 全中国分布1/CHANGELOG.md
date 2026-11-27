# Changelog · 《中国各产业版图分布图谱》

> 本文件遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/) 规范，记录《中国各产业版图分布图谱》从省级地图 MVP、56 产业初版到 60 产业全量扩展及年鉴数据核验的迭代历程。

---

## [v0.4.0] - 🚧 进行中 (2026-11-27)

> **迭代目标**：对 60 个核心产业进行国家统计年鉴/行业公报实据核验，并全面替换低质或图文不符的实拍配图。

### 📊 data (年鉴 OCR 与多源核验)
- 在 `scripts/parts/` 中通过统计年鉴抓图、OCR 识别与交叉检索（`_ocr_industry.json`、`_ocr_extra.json`、`_yb_*.jpg` 等），逐项核对金融、建筑、电商、原煤、发电、水电、天然气、茶叶、渔业、快递、造船、软件、香港 GDP 等细分产业各省市占比。
- 持续更新主数据文件 [full_60_data.json](file:///d:/03_工作项目/做视频/全中国分布1/web/data/full_60_data.json)。

### 🐛 fix (配图替换与 UI 微调)
- 新增并执行 [fix_bad_photos.py](file:///d:/03_工作项目/做视频/全中国分布1/scripts/fix_bad_photos.py) 与 [fix_remaining_photos.py](file:///d:/03_工作项目/做视频/全中国分布1/scripts/fix_remaining_photos.py)，替换不合格实拍图并同步更新 [photo_credits.json](file:///d:/03_工作项目/做视频/全中国分布1/web/data/photo_credits.json)。
- 优化 [app.js](file:///d:/03_工作项目/做视频/全中国分布1/web/app.js) 渲染表现。

### 📝 待完成 (TODO)
- [ ] 完成全量 60 产业年鉴核验与 Playwright 溢出巡检
- [ ] BGM 选曲混音与 30fps 节拍对齐
- [ ] 压制 1080p CRF-14 成片与封面/简介制作

---

## [v0.3.0] - 2026-11-27

> **里程碑**：从 56 产业扩展至 **8 大板块 × 60 核心产业**，拆分合并赛道。

### ✨ feat & 📊 data
- **56 → 60 产业升级**：新增 [catalog_60.py](file:///d:/03_工作项目/做视频/全中国分布1/scripts/catalog_60.py) 与 [build_60_data.py](file:///d:/03_工作项目/做视频/全中国分布1/scripts/build_60_data.py)，合并 `quant_A~D.json`、`hubs_AB/CD.json`、`narrative_AB/CD.json` 与 `split_8_extra.json`（拆分 8 个独立产业，严格校验零斜杠、34 省级行政区份额归一化至 `100.0%`）。
- **配图补齐**：新增 [fetch_new_5_photos.py](file:///d:/03_工作项目/做视频/全中国分布1/scripts/fetch_new_5_photos.py) 与 [fix_39_photos.py](file:///d:/03_工作项目/做视频/全中国分布1/scripts/fix_39_photos.py)，同步更新 [index.html](file:///d:/03_工作项目/做视频/全中国分布1/web/index.html) 与 [styles.css](file:///d:/03_工作项目/做视频/全中国分布1/web/styles.css)，生成 `output/preview_60/` 验证图。

---

## [v0.2.0] - 2026-11-27

> **里程碑**：完成 56 产业全量数据组装与首轮自动化校验。

- **📊 data**：通过 [catalog_56.py](file:///d:/03_工作项目/做视频/全中国分布1/scripts/catalog_56.py) 与 [build_56_data.py](file:///d:/03_工作项目/做视频/全中国分布1/scripts/build_56_data.py) 生成 [full_56_data.json](file:///d:/03_工作项目/做视频/全中国分布1/web/data/full_56_data.json)，并通过 [verify_all_56.py](file:///d:/03_工作项目/做视频/全中国分布1/scripts/verify_all_56.py) 校验后输出 `output/preview_56/`。
- **🎨 assets**：通过 [fetch_china_photos.py](file:///d:/03_工作项目/做视频/全中国分布1/scripts/fetch_china_photos.py) 批量下载中国各产业高清实拍图。

---

## [v0.1.0 - MVP] - 2026-11-26

> **原型孵化期**：打通中国省级行政区合规地图与 11 页 MVP 渲染。

- **✨ feat**：通过 [fetch_china_map.py](file:///d:/03_工作项目/做视频/全中国分布1/scripts/fetch_china_map.py) 获取合规中国省级底图，配合 [provinces_meta.js](file:///d:/03_工作项目/做视频/全中国分布1/web/js/provinces_meta.js)、[build_mvp_data.py](file:///d:/03_工作项目/做视频/全中国分布1/scripts/build_mvp_data.py) 与 [verify_mvp.py](file:///d:/03_工作项目/做视频/全中国分布1/scripts/verify_mvp.py) 生成 [mvp_data.json](file:///d:/03_工作项目/做视频/全中国分布1/web/data/mvp_data.json) 与 11 页 `output/mvp_preview/`。
