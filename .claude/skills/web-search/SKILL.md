---
name: web-search
description: 增强搜索工具，使用 Tavily 和 Firecrawl API 进行深度网络搜索和网页内容抓取。使用场景：(1) 搜索保险行业最新资讯和趋势，(2) 抓取指定网页内容转为 Markdown，(3) 素材研究时需要网络信息补充，(4) 验证文章中引用的数据和事实。
---

# Web Search Skill

增强搜索工具，提供两个核心能力：Tavily 网络搜索和 Firecrawl 网页抓取。

## 工具一：Tavily 搜索

搜索网络内容，返回结构化结果和 AI 摘要。

```bash
# 基本搜索
python3 scripts/search.py "搜索关键词"

# 深度搜索（更多结果、更详细）
python3 scripts/search.py "搜索关键词" --search-depth advanced --max-results 10

# 搜索新闻
python3 scripts/search.py "搜索关键词" --topic news

# 包含 AI 摘要
python3 scripts/search.py "搜索关键词" --include-answer
```

脚本路径：`.claude/skills/web-search/scripts/search.py`

## 工具二：Firecrawl 网页抓取

抓取网页内容并转为干净的 Markdown。

```bash
# 抓取网页
python3 scripts/crawl.py "https://example.com/article"

# 只提取主要内容
python3 scripts/crawl.py "https://example.com/article" --only-main

# 保存到文件
python3 scripts/crawl.py "https://example.com/article" --output "个人素材库/网络素材/文章.md"
```

脚本路径：`.claude/skills/web-search/scripts/crawl.py`

## 写作工作流集成

在10步写作流程的第3步（素材研究）中使用：

1. 用 Tavily 搜索行业趋势和数据
2. 用 Firecrawl 抓取优质参考文章
3. 将抓取内容保存到 `个人素材库/网络素材/`

## 环境配置

API key 存放在 `.claude/skills/web-search/.env`，参考 `.env.example`。
