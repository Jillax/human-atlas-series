# 人类文明现代科技的全球版图

> **在线交互网页**：[https://jillax.github.io/human-atlas-series/tech/](https://jillax.github.io/human-atlas-series/tech/)

1950–2026 年全球科技实力的 1920×1080 交互图谱，共 75 页，其中 72 页为领域页。已交付成片为 `v5.4.6`。交互页高校榜采用 OpenAlex 2021–2025 定榜，成片尚未按这版榜单重渲。

制作说明、数据方法和重渲命令见 [Tech/README.md](Tech/README.md)。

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
