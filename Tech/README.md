# 第一部 · 人类现代科技史实力图谱（1950–2026）

当前本地成片为 **v5.4.6**，共 75 页，其中 72 页为领域页。[打开成片](release/人类现代科技史实力图谱_1950-2026_1080p_v5.4.6.mp4) · [B 站封面](release/B站封面_16x9.png) · [投稿简介](release/B站投稿简介.md) · [版本记录](CHANGELOG.md)

## 文件放在哪里

| 目录 | 用途 |
| --- | --- |
| `release/` | 当前成片和投稿素材。历版完整 MP4 收在 `release/archive/`，可按文件名中的版本号查找。 |
| `web/` | 浏览器预览和视频渲染共用的页面。入口为 `index.html`，主要交互在 `app.js`，样式在 `styles.css`。 |
| `web/data/`、`web/assets/` | 页面读取的数据和素材。`full_60_data.json` 沿用早期文件名，目前包含 72 个领域。 |
| `scripts/` | 数据抓取、整理、音频制作和视频渲染脚本。脚本旁的 JSON 和 `cache_rankings/` 包含制作输入。 |
| `output/` | 渲染工作区。`beat_schedule.json` 记录切页时间，`_bgm_master_synthwave.m4a` 是配套母带，`clips_hq/` 保存逐页视频。 |
| `output/danmaku_alignment/`、`output/_audio_diag/` | 弹幕对齐资料和音频诊断结果。弹幕工具会读取上一级目录的节拍表。 |
| `output/archive/` | `previews/` 收历次页面截图和验收结果，`samples/` 收临时 MP4 片段，`logs/` 收历史渲染日志。 |

## 接着制作

以下命令从系列工作区根目录（即 `Tech` 的上一级）运行。

**预览页面**　运行后用浏览器打开 <http://127.0.0.1:8765/index.html?slide=0>，用左右方向键翻页。

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory Tech/web
```

**修改领域数据**　当前领域目录是 `scripts/fields_catalog_v5.py`，合成入口仍叫 `scripts/build_v4_data.py`。它会写回页面数据、地图脚本和方法说明。调整排名前可查阅[数据方法](DATA_METHODOLOGY_60.md)和[机构排名方法](INSTITUTION_METHODOLOGY_72.md)。

**更新右下角高校榜**　72 个领域的上屏版共 576 席，采用 OpenAlex 2021–2025 年三套文献检索。方法、逐页结果和逐席论文见[高校定榜](output/frontier_ranking_72/高校定榜_方法与结果.md)。旧片所用的榜单及原始统计口径保存在[旧榜说明](INSTITUTION_METHODOLOGY_72.md)中。右栏企业与项目的简注和实绩仍在四份 enrich 文件和 `scripts/industry_role_notes.json` 中维护。

```powershell
python Tech/scripts/rank_frontier_release.py
python Tech/scripts/frontier_release_data.py
python Tech/scripts/verify_rankings.py
python Tech/scripts/report_frontier_release.py
python Tech/scripts/preview_frontier_release.py
```

重算使用 `output/frontier_ranking_72` 的逐篇固定快照及两套机构分组存档。各页记录五年发文量下限、去重署名、达门槛候选数和名次敏感性。编排渲染只需已存的 `scripts/cache_rankings/frontier_top8_all72.json`，合成入口和页面数据补丁均读取这份定榜文件。

**重新压制**　安装 Python、Playwright 及 Chromium，并确保 FFmpeg 和 ffprobe 可用。下面的命令使用现有节拍表，重新生成逐页视频，把整片写到工作目录。节拍表中的 `master_audio` 是本机绝对路径，迁移项目后需更新。

```powershell
python Tech/scripts/render_video.py --beat-schedule Tech/output/beat_schedule.json --output Tech/output/out.mp4 --force --workers 3
```

验收后，将带版本号的成片放入 `release/`，把上一版移入 `release/archive/`，并在 `CHANGELOG.md` 记录改动。历史日志中的文件路径保留生成当时的写法。
