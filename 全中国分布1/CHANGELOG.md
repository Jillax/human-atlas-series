# Changelog · 《中国各产业版图分布图谱》

> 本文件遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/) 规范，记录《中国各产业版图分布图谱》从省级地图 MVP、56 产业初版到 60 产业全量扩展及年鉴数据核验的迭代历程。

---

## 2026-11-29 统一产业专题页结构

- 60 个专题统一采用产业发展里程碑、区域分工、特色产业集群、代表企业与机构。每页里程碑按年份展示，集群及主体保留省区标签。
- 区域分工读取专题叙事数据。统计指标、代表指标、样本营收和待复核状态在地图旁显示。样本页的区域分工与代表企业列表保留独立的选录口径。
- 片头、总览和片尾统一采用 8 大板块、60 个专题的表述。省级底图及南海插图按图例对应的统计档位着色。

## 2026-11-28 剩余32项按获准代表口径补齐

- 用户明确接受“采用可追溯的代表性指标，并同步写明口径”。剩余32项全部建立来源及计算凭据，60张产业页均有来源；该状态表示按获准代表口径完成，不表示60个复合产业都取得了全口径分省官方统计。
- 5项使用2024年官方或行业协会代表指标：风力发电量、协会所列核电机组发电量、民用钢质船舶产量、铁路机车产量、电工仪器仪表产量。各页明确写出与原产业标题的范围差异。
- 27项使用2024营收上市企业样本，按2026年11月采集时注册地或经营总部归集。保存逐企业代码、名称、原始收入、注册地、筛选规则及汇率；百分比分母是该项所选样本收入，不能解释为全行业全国份额。合并收入包含异地、境外经营，部分上市母子公司可能重复。
- 半导体和光电样本加入台湾上市、上柜公司2024年12月累计营收。会展零售、旅游酒店样本加入港澳企业或明示分部，逐项说明财年、分部及行业范围差异，不将这些样本称为官方全行业数据。
- 页面同步使用“样本首位地区”“样本营收占比”等标识，并以实际数据重写32项分布说明。原有28项补抓结果保留。
- 清单：`scripts/parts/codex_completion_32.json`；逐项凭据：`scripts/parts/codex_representative_audit_2024.json`；可复算脚本：`scripts/complete_representative_32.py`。
- 完成后复核：新增32项分母、逐企业金额及分省加总检查通过；全部63页巡检 JavaScript 错误0、容器溢出0。

---

## 2026-11-28 补抓进度（尚未全部完成）

- 本轮新增畜牧业产值、水产品产量、蔬菜水果合计产量三项官方分省数据，以及明确标注计算规则的油气三项等权指数。有出处的地图项由 24 项增至 28 项，32 项仍待补齐；有出处不等于原复合产业全口径已核完。
- 找到国家数据新版公开查询接口，保存请求参数、原始响应和指标目录。蔬菜、水果各有 31 省完整数据；原油、天然气和原油加工量也已保存并核对全国合计。
- 船舶、机车、电工仪表、风力发电等只保存原始组成数据，不以民用钢质船舶产量替代造船完工量，不以普通机车替代高铁装备，不以电工仪表替代整个仪器仪表行业。
- 原始数据保存在 `scripts/parts/codex_raw_2024.json`，待补项及具体缺口保存在 `scripts/parts/codex_missing_status.json`。无来源页面的指标说明改为“区域分布估计（分省数据待核验）”。
- 合并后 63 页巡检：JavaScript 错误 0，容器溢出 0。该巡检仅验证页面，不表示全部数据已核验。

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
