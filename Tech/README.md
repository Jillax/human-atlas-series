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

**更新右下角榜单**　从工作区根目录依次运行以下命令。第一步读取已保存的 OpenAlex、CSRankings 和 Crossref 专题样本，重算各领域的机构得分、并列名次、权重敏感性与审计表，第二步把结果写入网页。专题词在 `scripts/crossref_field_queries.json`；新检索项由 `scripts/fetch_institution_samples.py` 抓取。该脚本会按请求参数识别并更新改过的检索项。右栏案例在四份 v4/v5 enrich 文件中维护。

```powershell
python Tech/scripts/apply_quant_institutions.py
python Tech/scripts/build_v4_data.py
```

**重新压制**　安装 Python、Playwright 及 Chromium，并确保 FFmpeg 和 ffprobe 可用。下面的命令使用现有节拍表，重新生成逐页视频，把整片写到工作目录。节拍表中的 `master_audio` 是本机绝对路径，迁移项目后需更新。

```powershell
python Tech/scripts/render_video.py --beat-schedule Tech/output/beat_schedule.json --output Tech/output/out.mp4 --force --workers 3
```

验收后，将带版本号的成片放入 `release/`，把上一版移入 `release/archive/`，并在 `CHANGELOG.md` 记录改动。历史日志中的文件路径保留生成当时的写法。
