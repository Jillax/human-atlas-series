# 人类图谱系列

**[各项目加权设计](https://jillax.github.io/human-atlas-series/)** · **[科技图谱交互网页](https://jillax.github.io/human-atlas-series/tech/)** · **[科技图谱国家与地区积分榜](https://jillax.github.io/human-atlas-series/tech/?slide=74)**

《人类文明现代科技的全球版图》覆盖 1950–2026 年，共 76 页，其中 72 页为领域页。当前成片为 `v5.4.11`。国家与地区分领域采用 100/0、50/50、30/70 三种科研与产业权重，跨领域等权累计。高校榜采用 90% 跨年代科研证据与 10% OpenAlex 近五年综合指标。

在线首页同时说明人文社科 72 领域的三维权重、中国产业专题的统计分母与油气等权指数，以及美国国会党团历史榜的八维权重。科技图谱交互页和源代码可在线访问。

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
