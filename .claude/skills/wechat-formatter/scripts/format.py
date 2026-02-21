#!/usr/bin/env python3
"""
微信公众号文章格式化工具
将 Markdown 转换为带 Nikkei 主题样式的 HTML
"""

import base64
import os
import re
import sys
from pathlib import Path


def read_file(path):
    """读取文件内容"""
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def read_css():
    """读取 CSS 样式"""
    css_path = Path(__file__).parent / "nikkei.css"
    return read_file(css_path)


def read_moments_css():
    """读取朋友圈素材 CSS 样式"""
    css_path = Path(__file__).parent.parent / "moments.css"
    return read_file(css_path)


def markdown_to_html(markdown):
    """简单的 Markdown 转 HTML（核心语法）"""
    html = markdown

    # 标题
    html = re.sub(r"^# (.+)$", r"<h1>\1</h1>", html, flags=re.MULTILINE)
    html = re.sub(r"^## (.+)$", r"<h2>\1</h2>", html, flags=re.MULTILINE)
    html = re.sub(r"^### (.+)$", r"<h3>\1</h3>", html, flags=re.MULTILINE)
    html = re.sub(r"^#### (.+)$", r"<h4>\1</h4>", html, flags=re.MULTILINE)

    # 粗体和斜体
    html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html)
    html = re.sub(r"\*(.+?)\*", r"<em>\1</em>", html)

    # 链接
    html = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', html)

    # 图片
    html = re.sub(r"!\[(.+?)\]\((.+?)\)", r'<img src="\2" alt="\1">', html)

    # 引用
    html = re.sub(r"^> (.+)$", r"<blockquote>\1</blockquote>", html, flags=re.MULTILINE)

    # 代码
    html = re.sub(r"`(.+?)`", r"<code>\1</code>", html)

    # 段落（连续的非空行）
    lines = html.split("\n")
    result = []
    in_paragraph = False
    paragraph_content = []

    for line in lines:
        stripped = line.strip()
        if not stripped:
            if in_paragraph:
                result.append(f"<p>{' '.join(paragraph_content)}</p>")
                paragraph_content = []
                in_paragraph = False
            result.append("")
        elif stripped.startswith("<"):
            if in_paragraph:
                result.append(f"<p>{' '.join(paragraph_content)}</p>")
                paragraph_content = []
                in_paragraph = False
            result.append(stripped)
        else:
            if not in_paragraph:
                in_paragraph = True
            paragraph_content.append(stripped)

    if in_paragraph:
        result.append(f"<p>{' '.join(paragraph_content)}</p>")

    return "\n".join(result)


def image_to_base64(image_path):
    """将图片转换为 Base64"""
    try:
        with open(image_path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
            ext = Path(image_path).suffix.lower()
            mime = {
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".png": "image/png",
                ".gif": "image/gif",
            }.get(ext, "image/jpeg")
            return f"data:{mime};base64,{data}"
    except:
        return None


def process_images(html, base_dir):
    """处理图片路径，转换为 Base64"""

    def replace_image(match):
        src = match.group(2)
        alt = match.group(1)

        # 如果是 URL，保持不变
        if src.startswith("http"):
            return match.group(0)

        # 本地路径转 Base64
        image_path = Path(base_dir) / src
        if image_path.exists():
            base64_data = image_to_base64(image_path)
            if base64_data:
                return f'<img src="{base64_data}" alt="{alt}">'

        return match.group(0)

    return re.sub(r'<img src="(.+?)" alt="(.+?)">', replace_image, html)


def inline_styles(html, css, theme_class="nikkei-theme"):
    """将 CSS 样式内联到 HTML"""
    # 提取样式规则
    style_map = {}
    pattern = rf"\.{theme_class}\s+([a-z0-9]+)\s*\{{([^}}]+)\}}"
    for match in re.finditer(pattern, css, re.IGNORECASE):
        tag = match.group(1)
        styles = match.group(2).strip()
        # 清理样式
        styles = re.sub(r"\s+", " ", styles)
        styles = re.sub(r"\s*!\s*important", "", styles)
        style_map[tag] = styles

    # 应用样式到标签
    for tag, styles in style_map.items():
        html = re.sub(f"<{tag}([^>]*)>", f'<{tag}\\1 style="{styles}">', html)

    return html


def inline_moments_styles(html):
    """为朋友圈素材文章内联样式 - 手账日记风"""
    # h2 标题样式
    html = re.sub(
        r"<h2>",
        '<h2 style="font-size:16px;font-weight:600;color:#5D4E37;margin:28px 0 0 0;padding:16px 18px 14px;background:linear-gradient(135deg,#FFF9F0 0%,#FDF5E6 100%);border-radius:8px 8px 0 0;border-left:3px solid #D4A574;">',
        html,
    )

    # h3 标题样式
    html = re.sub(
        r"<h3>",
        '<h3 style="font-size:15px;font-weight:600;color:#7B9E89;margin:14px 0 10px 0;padding:0 18px;background:#FFFEF9;">',
        html,
    )

    # 段落样式
    html = re.sub(
        r"<p>",
        '<p style="font-size:15px;color:#4A4A4A;margin:0;padding:14px 18px;background:#FFFEF9;text-align:justify;letter-spacing:0.3px;line-height:1.9;">',
        html,
    )

    # 引用样式
    html = re.sub(
        r"<blockquote>",
        '<blockquote style="background:#FDF8F3;border-radius:6px;padding:14px 16px;margin:10px 18px;border:none;border-left:2px solid #E8B89D;">',
        html,
    )

    # 强调样式
    html = re.sub(r"<strong>", '<strong style="color:#C17F59;font-weight:600;">', html)

    html = re.sub(r"<em>", '<em style="color:#7B9E89;font-style:normal;">', html)

    return html


def format_article(markdown_path, output_path=None, is_moments=False):
    """格式化文章

    Args:
        markdown_path: Markdown 文件路径
        output_path: 输出路径（可选）
        is_moments: 是否为朋友圈素材文章
    """
    # 读取 Markdown
    markdown = read_file(markdown_path)

    # 转换为 HTML
    html = markdown_to_html(markdown)

    # 处理图片
    base_dir = Path(markdown_path).parent
    html = process_images(html, base_dir)

    # 根据文章类型选择样式
    script_dir = Path(__file__).parent.parent

    if is_moments:
        css = read_moments_css()
        theme_class = "moments-theme"
        # 朋友圈素材使用普通文章的头尾
        header = read_file(script_dir / "header.html")
        footer = read_file(script_dir / "footer.html")
        # 使用专用的朋友圈样式内联函数
        html = inline_moments_styles(html)
    else:
        css = read_css()
        theme_class = "nikkei-theme"
        header = read_file(script_dir / "header.html")
        footer = read_file(script_dir / "footer.html")
        # 内联样式
        html = inline_styles(html, css, theme_class)

    # 包装完整 HTML
    full_html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>格式化文章</title>
<style>
{css}
</style>
</head>
<body>
<div class="{theme_class}">
{header}
{html}
{footer}
</div>
</body>
</html>"""

    # 输出路径
    if not output_path:
        output_path = base_dir / "格式化文章.html"

    # 保存
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(full_html)

    print(f"✅ 格式化完成：{output_path}")
    return output_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 format.py <文章路径> [输出路径] [--moments]")
        sys.exit(1)

    markdown_path = sys.argv[1]
    output_path = None
    is_moments = False

    for arg in sys.argv[2:]:
        if arg == "--moments":
            is_moments = True
        else:
            output_path = arg

    format_article(markdown_path, output_path, is_moments)
