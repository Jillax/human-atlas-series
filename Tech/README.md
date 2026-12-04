# 人类文明现代科技的全球版图（1950–2026）

当前本地成片为 **v5.4.11**，共 76 页，其中 72 页为领域页。成片位于本地 `release/人类现代科技史实力图谱_1950-2026_1080p_v5.4.11.mp4`。[加权设计](https://jillax.github.io/human-atlas-series/methodology.html#tech) · [B 站封面](release/B站封面_16x9.png) · [投稿简介](release/B站投稿简介.md) · [版本记录](CHANGELOG.md)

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

成片的「各国积分排行」位于 **30:22.067–30:46.067**，随后为「制作说明与致谢」。

以下命令从系列工作区根目录（即 `Tech` 的上一级）运行。

**预览页面**　运行后用浏览器打开 <http://127.0.0.1:8765/index.html?slide=0>，用左右方向键翻页。

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory Tech/web
```

**修改领域数据**　当前领域目录是 `scripts/fields_catalog_v5.py`，合成入口仍叫 `scripts/build_v4_data.py`。它会写回页面数据、地图脚本和方法说明。调整排名前可查阅[数据方法](DATA_METHODOLOGY_60.md)和[机构排名方法](INSTITUTION_METHODOLOGY_72.md)。

**更新右下角高校榜**　72 个领域各列八所高校。1950–2026 年论文按期分组，2026 年检索截止到 12 月 2 日。各年代的公开研究证据占总分 90%，2021–2025 年的 OpenAlex 综合指标另占 10%。方法摘要见[加权设计](https://jillax.github.io/human-atlas-series/methodology.html#tech)，完整方法与逐席依据保存在本地 `output/university_history/`。

```powershell
python Tech/scripts/rank_university_history.py
python Tech/scripts/frontier_release_data.py
python Tech/scripts/verify_rankings.py
python Tech/scripts/preview_frontier_release.py
```

历史榜的重算和逐席复核需要本地 `output/university_history` 的 OpenAIRE 样本、专业刊 DOI 样本、ROR 快照和既有近五年分项。网页数据合成和视频渲染使用仓库中的 [72 领域高校榜快照](scripts/cache_rankings/history_top8_all72.json)。没有原始快照的检出副本可以运行 `verify_rankings.py` 检查页面与已发布榜单快照是否一致。

**重新压制**　安装 Python、支持 Clock API 的 Playwright 及 Chromium，并确保 FFmpeg 和 ffprobe 可用。下面的命令使用现有节拍表，重新生成逐页视频，把整片写到工作目录。节拍表中的 `master_audio` 是本机绝对路径，迁移项目后需更新。

```powershell
python Tech/scripts/render_video.py --beat-schedule Tech/output/country_ranking_video/beat_schedule_with_country_ranking.json --output Tech/output/out.mp4 --force --workers 3
```

验收后，将带版本号的成片放入 `release/`，把上一版移入 `release/archive/`，并在 `CHANGELOG.md` 记录改动。历史日志中的文件路径保留生成当时的写法。
