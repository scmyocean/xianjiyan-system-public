#!/usr/bin/env python3
"""
检查并修复配图建议.md中的中文引号问题

策略：
1. 将所有中文引号替换为英文引号
2. 使用 json.loads 和 json.dumps 重新格式化，自动处理转义
"""

import json
import re
import sys
from pathlib import Path


def fix_json_in_markdown(content):
    """修复 Markdown 中的 JSON 代码块"""
    # 提取 JSON 代码块
    match = re.search(r"```json\s*\n(.*?)\n```", content, re.DOTALL)

    if not match:
        return content, False, "未找到 JSON 代码块"

    json_str = match.group(1)

    # 检查是否有中文引号
    has_chinese_quotes = (
        "\u201c" in json_str  # "
        or "\u201d" in json_str  # "
        or "\u2018" in json_str  # '
        or "\u2019" in json_str  # '
    )

    if not has_chinese_quotes:
        # 验证 JSON 是否有效
        try:
            json.loads(json_str)
            return content, False, "格式正确，无需修复"
        except json.JSONDecodeError as e:
            return content, False, f"JSON 格式错误但无中文引号: {e}"

    # 替换所有中文引号为英文引号
    fixed_json = json_str.replace("\u201c", '"').replace("\u201d", '"')
    fixed_json = fixed_json.replace("\u2018", "'").replace("\u2019", "'")

    # 验证修复后的 JSON
    try:
        data = json.loads(fixed_json)
        # 重新格式化 JSON，确保格式正确（会自动处理转义）
        formatted_json = json.dumps(data, indent=2, ensure_ascii=False)
        new_content = (
            content[: match.start(1)] + formatted_json + content[match.end(1) :]
        )
        return new_content, True, "修复成功"
    except json.JSONDecodeError as e:
        # 简单替换失败，返回原内容
        return content, False, f"修复失败: {e}"


def check_and_fix_config(file_path):
    """检查并修复配图建议文件"""
    file_path = Path(file_path)

    if not file_path.exists():
        print(f"❌ 文件不存在: {file_path}")
        return False

    # 读取文件
    content = file_path.read_text(encoding="utf-8")

    # 修复 JSON
    new_content, was_fixed, message = fix_json_in_markdown(content)

    if not was_fixed:
        if "格式正确" in message:
            print(f"✅ {message}")
            return True
        else:
            print(f"❌ {message}")
            return False

    # 写回文件
    file_path.write_text(new_content, encoding="utf-8")

    print(f"⚠️  发现中文引号，正在修复...")
    print(f"✅ 已修复中文引号")
    return True


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("用法: python3 fix_quotes.py <配图建议.md路径>")
        sys.exit(1)

    success = check_and_fix_config(sys.argv[1])
    sys.exit(0 if success else 1)
