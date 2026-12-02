# 国会党团八维雷达

第 114–119 届美国国会党团的八维雷达。可核名册的党团先打分，综合指数前 30 做成 1920×1080 成片。

口径见 [METHODOLOGY.md](METHODOLOGY.md)。

## 目录

| 路径 | 内容 |
| --- | --- |
| `METHODOLOGY.md` | 八轴定义、等权、时间窗、空值规则 |
| `scripts/` | 名单解析、名册对照、投票、筹款、声量和打分 |
| `data/raw/` | 下载的原始文件 |
| `data/ledgers/` | 法案、否决、背书、盟友四本台账 |
| `data/pilot_scores.json` | 7 个对照党团的分项 |
| `data/board.json` | 32 个可打分党团，以及 Top 30 |
| `data/axis_coverage.md` | 每轴有什么、缺什么 |
| `web/deck.html` | 预览页，方向键翻场 |
| `output/国会党团八维_Top30.mp4` | 成片，34 张，每张 20 秒 |

## 重跑

在仓库根目录执行。CMO 的 PDF 解析完就删除，避免把名单里的职员邮箱留在仓库里。FEC 分周期接口容易返回 429；这一轮的收据已经记在 `data/fec_committees.json`，窗口是 2025-01-01 至 2026-10-14。

```powershell
python congress/scripts/fetch_cmo_lists.py
python congress/scripts/parse_cmo_lists.py
python congress/scripts/fetch_reference.py
python congress/scripts/build_rosters.py
python congress/scripts/score_axis2.py
python congress/scripts/score_axis5.py
python congress/scripts/score_pilot.py
python congress/scripts/expand_rosters.py
python congress/scripts/score_board.py
```

打分读的是已经落盘的名册、委员会、投票、维基浏览和 FEC 收据。职员邮箱不会写进 JSON。

预览页面：用浏览器打开 `web/deck.html`，方向键翻场。

```powershell
python congress/scripts/build_deck.py
python congress/scripts/render_video.py
```

成片写到 `output/国会党团八维_Top30.mp4`。每张画面 20 秒。配乐用古风 DJ 库里码率不低于 180kbps 的曲目拼接，小时级循环曲不放进去。
