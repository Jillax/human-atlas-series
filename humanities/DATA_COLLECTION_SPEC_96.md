# 《人类现代人文社科实力图谱 (1950–2026)》96 领域增量数据抓取与构建任务书

> **基准目录**：[catalog_96.py](file:///d:/03_工作项目/做视频/humanities/scripts/catalog_96.py)（2 部类 × 13 族 × 37 子群 × 96 领域）  
> **复用率**：既有 `catalog_60.py` 的 **60 个领域 100% 原样保留 `slug`**，其 OpenAlex 缓存（`web/data/cache_60/`）、QS 23 学科表、Batch 1–4 外部奖项与配图全部无损复用。  
> **本次增量范围**：仅需针对 **36 个新增领域**（以及 4 个新增 QS 学科 + Batch 5 专项奖项/官方指标）执行抓取、清洗与富化。

---

## 总览：6 大任务模块与依赖顺序

| 阶段 | 任务编号 | 任务名称 | 覆盖范围 | 产出文件 | 预计耗时 / 难度 |
| :---: | :---: | :--- | :--- | :--- | :--- |
| **P1** | **T1** | OpenAlex 主题发现与高被引分国别抓取 | 新增 36 领域（1950–2025） | `openalex_topics_96.json` + `web/data/cache_96_new/*.json` | 自动脚本（~5–8 分钟） |
| **P1** | **T2** | QS 2025 学科排名增量抓取（Top 30） | 新增 **4 个** QS 官方学科 | 合并写入 `external_batch3_qs_top30.json` | 人工/脚本核验（~10 分钟） |
| **P1** | **T3** | Batch 5 国际权威奖项与官方指标抓取 | 新增 **10 项** 专项奖项/指标 | `external_batch5_96_prizes.json` | 脚本解析 Wiki/官网（~15 分钟） |
| **P2** | **T4** | 苏联历史数据校准增量（1950–1991） | 新增 36 领域中的苏联强项（约 4 项） | `web/data/cache_soviet_96.json` | 复用 `fetch_soviet_humanities.py` |
| **P2** | **T5** | Wikimedia Commons 典藏配图拉取 | 新增 36 领域宽幅配图 + 署名 | `web/assets/photos/*.jpg` + `photo_credits.json` | 自动脚本 + 人工挑图 |
| **P3** | **T6** | 36 领域思想谱系富化与全量 96 合成 | 新增 36 领域文案/里程碑/城市星图 | `enrich_61_96.json` → `web/data/full_96_data.json` | 结构化编纂 + 自动校验 |

---

## 任务明细

### T1 · Track A：OpenAlex 新增 36 领域主题发现与文献抓取

- **目标**：为 `catalog_96.py` 中 `is_legacy_60 == False` 的 36 个新增领域，获取 1950–2025 年高被引学术文献（`cited_by_count:>15`，含 `article / book / book-chapter`）按作者机构国别（`country_code`）与年代分段（1950–1979 / 1980–2004 / 2005–2025）的真实统计。
- **字段过滤纪律**：
  - 严格限制在人文社科 OpenAlex Field ID 白名单：`12 (Arts & Humanities)`、`14 (Business/Management)`、`20 (Economics/Finance)`、`32 (Psychology)`、`33 (Social Sciences)`、`18 (Decision Sciences)`；
  - 仅对 `23 computational-corpus-linguistics` 额外允许 `17 (Computer Science)` 下纯 NLP/计算语言学主题，避免工程噪声污染。
- **需抓取的 36 个新增 `slug` 清单**：
  - **人文与艺术新增（9 项）**：`formal-logic`, `classics-ancient-history`, `cold-war-contemporary-history`, `sociolinguistics-pragmatics`, `applied-linguistics-sla`, `computational-corpus-linguistics`, `aesthetics-art-theory`, `visual-design-photo-fashion`, `theatre-dance-performing-arts`（其余 27 项人文均复用既有缓存）。
  - **经济学新增（3 项）**：`public-economics-taxation`, `labor-economics-human-capital`, `environmental-climate-economics`
  - **管理学与现代商学新增（5 项）**：`organizational-behavior-theory`, `marketing-consumer-behavior`, `accounting-corporate-governance`, `operations-supply-chain`, `innovation-entrepreneurship`
  - **政治学与国际关系新增（3 项）**：`geopolitics-strategic-studies`, `global-governance-orgs`, `peace-conflict-studies`
  - **法学与犯罪学新增（4 项）**：`constitutional-admin-law`, `civil-commercial-corporate-law`, `intellectual-property-law`, `criminal-law-criminology`
  - **社会学与人类学新增（2 项）**：`social-policy-welfare-work`, `medical-sociology-health-humanities`
  - **人文地理与区域研究新增（3 项）**：`human-economic-geography`, `migration-mobility-geography`, `area-studies-civilizations`
  - **心理学新增（1 项）**：`personality-psychometrics`
  - **教育学新增（4 项）**：`education-philosophy-curriculum`, `higher-education-studies`, `comparative-education-policy`, `learning-sciences-edtech`
  - **新闻传播与信息科学新增（2 项）**：`strategic-comm-advertising-pr`, `library-info-scientometrics`
- **验收标准**：
  - 36 个新领域全部生成 `web/data/cache_96_new/{slug}.json`；
  - 单领域 1950–2025 高被引文献总量 ≥ 5,000 篇（极少数细分如 `formal-logic` ≥ 2,000 篇），且 Top 10 国家无明显学科跑偏。

---

### T2 · Track B1：QS 2025 学科排名增量抓取（仅需补 4 个学科）

现有 `external_batch3_qs_top30.json` 已覆盖 23 个官方人文社科 QS 学科；对照 `catalog_96.py` 的 `qs_subjects` 映射，仅缺失以下 **4 个** QS 2025 官方学科 Top 30 席位表：

| 序号 | QS 2025 官方学科键名 | 对应中文 | 主要服务的领域 |
| :---: | :--- | :--- | :--- |
| 1 | `classics_ancient_history` | Classics & Ancient History | `11 古典学与古代文明史` |
| 2 | `marketing` | Marketing | `49 市场营销与消费者行为`、`92 战略传播与广告公关` |
| 3 | `development_studies` | Development Studies | `42 制度与发展经济学`、`76 人口迁徙与全球化地理` |
| 4 | `library_information_management` | Library & Information Management | `94 图书情报、档案与科学计量学` |

- **验收标准**：每学科录入官方 Top 30（含并列）大学名称、名次 `rank`、ISO-2 国别 `cc`（`UK` 统一映射 `GB`），并更新 `qs_subject_rankings_2025.py` 读取 `catalog_96.py` 中的 `qs_subjects`。

---

### T3 · Track B2：Batch 5 新增国际最高荣誉与官方指标（10 项）

现有 Batch 1 / 2 / 4 已覆盖诺奖、普利兹克、三大电影节、Skytte、Holberg、Berggruen、Kluge、Rumelhart、Sarton、Huxley、Malinowski、Vautrin Lud、Blue Planet、Grawemeyer、Templeton、World Press Photo、Siemens Music、高松宫殿下纪念世界文化奖、RePEc、UTD 商学院、UNESCO 遗产、WIPO Hague、ICJ、ICC 仲裁、全球博物馆等。

为补齐新增 36 领域的权威外部锚点，需新增 `external_batch5_96_prizes.json`，包含以下 **10 项可审计外部数据**：

| 序号 | 键名 | 奖项 / 官方指标 | 年份范围 | 主要服务的领域 |
| :---: | :--- | :--- | :---: | :--- |
| 1 | `rolf_schock_logic_philosophy` | Rolf Schock Prize（逻辑与哲学奖） | 1993–2025 | `03 逻辑学与形式哲学`、`01 分析哲学` |
| 2 | `acl_lifetime_achievement` | ACL Lifetime Achievement Award | 2002–2025 | `23 计算语言学与语料库语言学` |
| 3 | `hasselblad_photography_award` | Hasselblad Award（哈苏国际摄影奖） | 1980–2025 | `33 视觉传达、摄影与时尚史` |
| 4 | `ibsen_and_venice_theatre` | International Ibsen Award + 威尼斯双年展戏剧金狮奖 | 1998–2025 | `36 戏剧、舞蹈与表演艺术学` |
| 5 | `stockholm_criminology_prize` | Stockholm Prize in Criminology（斯德哥尔摩犯罪学奖） | 2006–2025 | `63 刑法学与现代犯罪学` |
| 6 | `yidan_education_prize` | Yidan Prize（一丹教育研究与教育发展奖） | 2017–2025 | `86–89 教育学（4 项）` |
| 7 | `price_medal_scientometrics` | Derek de Solla Price Memorial Medal（普赖斯科学计量学奖） | 1984–2025 | `94 图书情报、档案与科学计量学` |
| 8 | `wipo_ip_filings_pct_trademark` | WIPO 全球专利/商标/版权法治与 PCT 申请指标（平滑化） | 2024–2025 | `62 知识产权法学`、`52 创新管理与创业学` |
| 9 | `sipri_peace_research_nobel` | 诺贝尔和平奖（学术/国际组织类）+ 国际和平研究机构席位 | 1950–2025 | `57 全球治理`、`58 和平与冲突研究` |
| 10 | `ft_global_mba_research_top50` | Financial Times 全球商学院研究榜 Top 50 席位 | 2025 | `47–52 管理学与现代商学（6 项）` |

- **验收标准**：每项均记录完整获奖人/机构列表、所属国别（多重国籍或跨国合作采用分数拆分）、数据源 URL 与抓取时间戳。

---

### T4 · 苏联历史数据校准增量（1950–1991）

- **说明**：复用 `fetch_soviet_humanities.py` 逻辑，检查新增 36 领域在 1950–1991 年间的苏联学术强项；重点核验以下 4 个领域的俄文文献低估校准：
  1. `03 formal-logic`（苏联数理逻辑与构造数学学派：马尔可夫、诺维科夫、马季亚谢维奇）
  2. `11 classics-ancient-history`（苏联古代东方学与拜占庭/斯基泰史学派）
  3. `36 theatre-dance-performing-arts`（斯坦尼斯拉夫斯基体系、瓦赫坦戈夫、莫斯科艺术剧院与芭蕾舞学派）
  4. `56 geopolitics-strategic-studies`（冷战两极格局下的苏联大战略与安全研究）
- **产出**：`web/data/cache_soviet_96.json`。

---

### T5 · Wikimedia Commons 典藏配图拉取（新增 36 领域）

- **输入**：直接使用 `catalog_96.py` 中已写好的 36 条 `photo_query`。
- **要求**：横幅比例（宽 > 高，建议 ≥ 1200px 宽），优先选取历史建筑、图书馆、博物馆、学术地标或公有领域档案摄影；跳过低清、竖图或水印图，并在 `web/data/photo_credits.json` 中记录作者与 CC/PD 协议署名。

---

### T6 · 36 领域结构化富化与全量 96 领域合成

- **富化文件**：新建 `humanities/scripts/enrich_61_96.json`，结构与 `enrich_01_20.json` 完全一致，为每个新增领域提供：
  - 一句话核心命题（`proposition`）
  - 思想格局标签（`pattern_tag`，如 `英美实证主导 · 欧陆制度并行`）
  - 4 个代际演进节点（`1950s → 1970s → 1990s → 2020s`）
  - 3–4 个核心学派/重镇（`hubs`，含城市经纬度坐标，供地图星图渲染）
  - 3–4 位奠基人物与传世名作（`landmarks`）
- **全量合成**：升级 `build_humanities_data.py` 读取 `catalog_96.py`，合并 `cache_60/` + `cache_96_new/` + `qs_subject_rankings_2025.py` + `canon_prizes_2026.py` + `enrich_*.json`，输出 `web/data/full_96_data.json` 并运行全量 96 项数据完整性与分数守恒（各国份额总和 = 100.0%）校验。
