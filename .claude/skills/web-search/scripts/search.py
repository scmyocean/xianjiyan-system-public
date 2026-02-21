#!/usr/bin/env python3
"""
Tavily 搜索脚本
调用 Tavily Search API 进行网络搜索，返回结构化结果。
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path


def load_env():
    """从 .env 文件读取环境变量"""
    env_file = Path(__file__).parent.parent / ".env"
    env = {}
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                env[key.strip()] = value.strip()
    return env


def search(
    query,
    api_key,
    max_results=5,
    search_depth="basic",
    include_answer=False,
    topic="general",
):
    """调用 Tavily Search API"""
    url = "https://api.tavily.com/search"
    payload = {
        "api_key": api_key,
        "query": query,
        "max_results": max_results,
        "search_depth": search_depth,
        "include_answer": include_answer,
        "topic": topic,
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"API 错误 ({e.code}): {body}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"网络错误: {e.reason}", file=sys.stderr)
        sys.exit(1)


def format_results(result, query):
    """格式化搜索结果"""
    lines = [f'搜索: "{query}"', ""]

    if result.get("answer"):
        lines.append(f"AI 摘要: {result['answer']}")
        lines.append("")

    results = result.get("results", [])
    if not results:
        lines.append("未找到相关结果。")
        return "\n".join(lines)

    for i, item in enumerate(results, 1):
        title = item.get("title", "无标题")
        url = item.get("url", "")
        content = item.get("content", "")
        score = item.get("score", 0)

        lines.append(f"{i}. [{title}]")
        lines.append(f"   URL: {url}")
        if content:
            # 截断过长的摘要
            if len(content) > 300:
                content = content[:300] + "..."
            lines.append(f"   摘要: {content}")
        if score:
            lines.append(f"   相关度: {score:.2f}")
        lines.append("")

    lines.append(f"共 {len(results)} 条结果")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Tavily 网络搜索")
    parser.add_argument("query", help="搜索关键词")
    parser.add_argument(
        "--max-results", type=int, default=5, help="返回结果数量 (默认 5)"
    )
    parser.add_argument(
        "--search-depth",
        choices=["basic", "advanced"],
        default="basic",
        help="搜索深度 (默认 basic)",
    )
    parser.add_argument("--include-answer", action="store_true", help="包含 AI 摘要")
    parser.add_argument(
        "--topic",
        choices=["general", "news"],
        default="general",
        help="搜索主题 (默认 general)",
    )
    parser.add_argument("--raw", action="store_true", help="输出原始 JSON")

    args = parser.parse_args()

    env = load_env()
    api_key = env.get("TAVILY_API_KEY")
    if not api_key:
        print("错误: 未找到 TAVILY_API_KEY，请检查 .env 文件", file=sys.stderr)
        sys.exit(1)

    result = search(
        query=args.query,
        api_key=api_key,
        max_results=args.max_results,
        search_depth=args.search_depth,
        include_answer=args.include_answer,
        topic=args.topic,
    )

    if args.raw:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_results(result, args.query))


if __name__ == "__main__":
    main()
