# 中文视频元数据

公开视频的元数据，不含视频文件，也不含逐字稿。本目录是这条采集线的唯一数据集。下一次运行先读 `collection_manifest.json`，按其中的 `finished_slices` 去重，不要另起一套字段。

采集时间：2026-12-11 21:01（Asia/Shanghai）。来源是 TubeAlfred 的 YouTube 搜索（`youtube_search_query`），筛选为 `sort=popularity`、`type=video`、`upload_date=year`、第 1 页。仓库里没有 B 站或其他大陆平台的公开读取客户端，因此这一轮没有新增爬虫。

## 文件

| 文件 | 作用 |
| --- | --- |
| `videos.jsonl` | 一行一条视频，UTF-8 JSON |
| `collection_manifest.json` | 已完成的查询、本轮计数、下一次应跳过和应补的切片 |

去重键是 `platform` + `video_id`。同一视频被多条查询命中时合并到一行，查询词写入 `discovery_queries`。

## 字段

| 字段 | 含义 |
| --- | --- |
| `platform` | 平台。本轮全部为 `youtube` |
| `video_id` | 11 位 YouTube 视频 ID |
| `url` | 稳定观看地址 `https://www.youtube.com/watch?v={video_id}` |
| `title` | 搜索接口返回的标题原文 |
| `channel_name` | 频道名称 |
| `channel_id` | 频道 ID；缺失时为 `null` |
| `channel_handle` | 频道 handle；缺失时为 `null` |
| `channel_url` | `channel_id` 以 `UC` 开头时的频道地址，否则 `null` |
| `published_time_text` | 接口给出的相对时间，如 `5 months ago`。这是发布时间的原始依据 |
| `published_at` | 由相对时间换算的时间戳，精度见下一字段 |
| `published_at_precision` | 本轮恒为 `relative_approximate`。不要把它当成精确发布时间 |
| `view_count` | 与 `view_count_text` 对应的整数 |
| `view_count_text` | 接口原文 |
| `view_count_kind` | `views`（累计播放）或 `concurrent_viewers`（直播正在观看） |
| `like_count` | 本轮全部为 `null`。搜索结果不带点赞数 |
| `duration_seconds` | 时长秒数。直播可能为 `0` |
| `duration_text` | 时长原文 |
| `is_live` | 标题含直播标记，或播放数文案是正在观看 |
| `language` | `zh`：标题里中文占优势；`mixed`：中英都有且拉丁字母更多；`en`：标题为英文，但频道名含中文，因此保留 |
| `chinese_uploader` | 频道名含至少两个汉字时为 `true` |
| `category` | 主分类：`news`、`tech`、`education`、`entertainment`、`lifestyle`。多条查询命中时取目录顺序里的第一条 |
| `categories` | 全部命中分类 |
| `topic` | 主主题，如 `时事`、`人工智能`、`高考` |
| `topics` | 全部命中主题 |
| `discovery_queries` | 找到该视频的搜索词 |
| `discovery_surface` | 本轮为 `youtube_search` |
| `search_sort` | `popularity` |
| `search_type` | `video` |
| `search_upload_date` | `year` |
| `search_page` | `1` |
| `collected_at` | 写入数据集的 UTC 时间 |

保留规则：标题含中文，或频道名含中文。标题和频道都不含中文的结果已丢弃。`旅行 vlog 中国` 的 20 条结果都是外文旅行片，该切片记为已完成、保留 0 条。

## 本轮范围

已完成第 1 页、不要原样重跑的查询：

- 新闻：今日新闻、国际新闻 评论、财经新闻 解读、台湾 新闻、香港 新闻、央视新闻、股市 分析
- 科技：人工智能 讲解、手机 数码评测、芯片 半导体
- 教育：高考 复习、英语口语 学习、中国历史 讲解、高中数学 讲解、科普 中国
- 娱乐：电影解说、华语流行歌曲、相声、动漫解说
- 生活：家常菜 做法、旅行 vlog 中国（0 条保留）、穿搭 分享、居家健身

`youtube_trending` 没有地区参数，返回的是英文榜，未写入数据集。不要把它当成中国热榜再调一次。

## 下一次

从 `collection_manifest.json` 的 `next_queries` 继续，优先补旅行（改用「中国旅游」「旅游攻略」）、编程、游戏、纪录片、育儿和「本周热门」。已完成查询只在需要时翻第 2 页，或改 `sort` / `upload_date`。点赞数要等视频详情额度恢复后再补。大陆平台仍然只使用仓库里已有的公开读取方式。
