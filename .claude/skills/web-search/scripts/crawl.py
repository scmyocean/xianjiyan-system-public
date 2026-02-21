#!/usr/bin/env python3
"""
Firecrawl 网页抓取脚本
调用 Firecrawl API 抓取网页内容并转为 Markdown。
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


def crawl(url, api_key, only_main=False):
    """调用 Firecrawl Scrape API"""
    api_url = "https://api.firecrawl.dev/v1/scrape"
    payload = {
        "url": url,
        "formats": ["markdown"],
    }
    if only_main:
        payload["onlyMainContent"] = True

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        api_url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"API 错误 ({e.code}): {body}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"网络错误: {e.reason}", file=sys.stderr)
        sys.exit(1)


def format_result(result, url):
    """提取并格式化抓取结果"""
    if not result.get("success"):
        error = result.get("error", "未知错误")
        return f"抓取失败: {error}"

    data = result.get("data", {})
    markdown = data.get("markdown", "")
    metadata = data.get("metadata", {})

    lines = []
    title = metadata.get("title", "")
    if title:
        lines.append(f"# {title}")
        lines.append("")

    source_url = metadata.get("sourceURL", url)
    lines.append(f"来源: {source_url}")
    lines.append("")

    if markdown:
        lines.append(markdown)
    else:
        lines.append("未能提取到内容。")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Firecrawl 网页抓取")
    parser.add_argument("url", help="要抓取的网页 URL")
    parser.add_argument("--only-main", action="store_true", help="只提取主要内容")
    parser.add_argument("--output", "-o", help="保存到文件路径")
    parser.add_argument("--raw", action="store_true", help="输出原始 JSON")

    args = parser.parse_args()

    env = load_env()
    api_key = env.get("FIRECRAWL_API_KEY")
    if not api_key:
        print("错误: 未找到 FIRECRAWL_API_KEY，请检查 .env 文件", file=sys.stderr)
        sys.exit(1)

    result = crawl(
        url=args.url,
        api_key=api_key,
        only_main=args.only_main,
    )

    if args.raw:
        output = json.dumps(result, ensure_ascii=False, indent=2)
    else:
        output = format_result(result, args.url)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(output, encoding="utf-8")
        print(f"已保存到: {args.output}")
    else:
        print(output)


if __name__ == "__main__":
    main()
