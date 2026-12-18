# 数据可视化项目

**[在线项目展厅](https://jillax.github.io/human-atlas-series/)** · **[加权设计](https://jillax.github.io/human-atlas-series/methodology.html)**

《人类文明现代科技的全球版图》覆盖 1950–2026 年，共 76 页，其中 72 页为领域页。当前成片为 `v5.4.11`。国家与地区分领域采用 100/0、50/50、30/70 三种科研与产业权重，跨领域等权累计。高校榜采用 90% 跨年代科研证据与 10% OpenAlex 近五年综合指标。

## 在线图谱

人文社科与中国产业图谱正在调整数据口径和表现形式，现有交互版可继续浏览。

- **已发布** · [B 站视频](https://www.bilibili.com/video/BV1LtyzzYEzX/) · [全球科技](https://jillax.github.io/human-atlas-series/tech/) · [English version](https://jillax.github.io/human-atlas-series/tech/en.html) · [国家和地区积分榜](https://jillax.github.io/human-atlas-series/tech/?slide=74)
- **施工中** · [全球人文社科学术地图](https://jillax.github.io/human-atlas-series/humanities/) · [72 领域图谱](https://jillax.github.io/human-atlas-series/humanities/legacy_96.html)
- **施工中** · [中国各产业版图分布图谱](https://jillax.github.io/human-atlas-series/china/)
- **已发布** · [美国国会党团历史 Top 30](https://jillax.github.io/human-atlas-series/congress/top20/) · [第 119 届众议院八维雷达](https://jillax.github.io/human-atlas-series/congress/atlas/)

公开网页及各图谱的浏览资源见 [gh-pages 分支](https://github.com/Jillax/human-atlas-series/tree/gh-pages)。

制作说明、数据方法和重渲命令见 [Tech/README.md](Tech/README.md)。

## 计分记录

[浏览逐项目计分明细](https://jillax.github.io/human-atlas-series/methodology.html) · [下载完整记录 JSON](https://jillax.github.io/human-atlas-series/scoring-details.json)

在包含四个项目源数据的系列工作区内，可以运行 `python site/build_scoring_details.py --output site/scoring-details.json` 重新导出。发布时将 JSON 与方法页及展示脚本放在站点根目录。

## 本地预览

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory Tech/web
```

浏览器打开 <http://127.0.0.1:8765/index.html?slide=0>，用左右方向键翻页。

## 说明

- 前端、脚本和整理后的数据以 MIT License 开源。
- 成片与背景音乐不在仓库中。
- 地图底图保留藏南、阿克赛钦、台湾同色及南海十段线。
- OpenAlex 脚本只读取环境变量 `OPENALEX_API_KEY`，仓库内不存放密钥。
