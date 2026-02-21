#!/usr/bin/env python3
"""
一键发布脚本
自动执行：格式化 → 生成配图 → 发布到草稿箱
"""

import subprocess
import sys
from pathlib import Path


def publish_article(project_dir):
    """发布文章到草稿箱"""
    project_path = Path(project_dir)

    if not project_path.exists():
        print(f"❌ 项目文件夹不存在: {project_dir}")
        return False

    # 检查必需文件
    article_file = project_path / "文章正文.md"
    config_file = project_path / "配图建议.json"
    if not config_file.exists():
        config_file = project_path / "配图建议.md"

    if not article_file.exists():
        print("❌ 缺少文件: 文章正文.md")
        return False

    if not config_file.exists():
        print("❌ 缺少文件: 配图建议.json 或 配图建议.md")
        return False

    print("=" * 50)
    print("📝 开始发布流程")
    print("=" * 50)

    # 判断是否为朋友圈素材文章
    is_moments = project_path.name.startswith("朋友圈")
    if is_moments:
        print("📱 检测到朋友圈素材文章，使用专用样式")

    # 1. 格式化文章
    print("\n🔄 步骤 1/3: 格式化文章...")

    # 获取脚本所在目录的父目录（skills目录）
    skills_dir = Path(__file__).parent.parent.parent
    formatter_script = skills_dir / "wechat-formatter" / "scripts" / "format.py"

    cmd = [
        "python3",
        str(formatter_script),
        str(article_file),
    ]
    if is_moments:
        cmd.append("--moments")

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        print(f"❌ 格式化失败: {result.stderr}")
        return False

    print("✅ 格式化完成")

    # 2. 生成配图（如果不存在）
    print("\n🎨 步骤 2/3: 检查配图...")

    # 检查是否已有图片（封面图或公众号封面）
    images_dir = project_path / "images"
    has_images = False
    if images_dir.exists():
        cover_exists = any(
            f.name.startswith(("封面", "公众号封面")) and f.suffix in [".png", ".jpg"]
            for f in images_dir.iterdir()
        )
        if cover_exists:
            has_images = True
            print("✓ 检测到已有图片，跳过生成步骤")

    if not has_images:
        print("  未检测到图片，开始生成...")

        # 2.1 修复配图建议.md中的中文引号
        if config_file.suffix == ".md":
            print("  检查配图建议.md中的引号格式...")
            fix_quotes_script = (
                skills_dir / "image-generator" / "scripts" / "fix_quotes.py"
            )

            result = subprocess.run(
                ["python3", str(fix_quotes_script), str(config_file)],
                capture_output=True,
                text=True,
            )

            if result.returncode != 0:
                print(f"❌ 修复引号失败: {result.stderr}")
                return False

            if "已修复" in result.stdout:
                print("  ✓ 已修复中文引号")
            else:
                print("  ✓ 引号格式正确")

        # 2.2 生成配图
        image_generator_script = (
            skills_dir / "image-generator" / "scripts" / "generate.js"
        )

        result = subprocess.run(
            [
                "node",
                str(image_generator_script),
                "--config",
                str(config_file),
            ],
            capture_output=True,
            text=True,
        )

        if result.returncode != 0:
            print(f"❌ 生成配图失败: {result.stderr}")
            return False

        print("✅ 配图生成完成")

    # 3. 发布到草稿箱
    print("\n📤 步骤 3/3: 发布到草稿箱...")

    # 查找所有图片（优先从 images 目录查找）
    html_file = project_path / "格式化文章.html"
    cover_image = None
    content_images = []

    # 读取文章获取h2标题顺序
    article_file = project_path / "文章正文.md"
    h2_titles = []
    if article_file.exists():
        import re

        article_content = article_file.read_text(encoding="utf-8")
        h2_titles = re.findall(r"^## (.+)$", article_content, re.MULTILINE)

    # 在 images 目录和项目根目录查找图片
    all_content_images = []
    search_dirs = [images_dir, project_path] if images_dir.exists() else [project_path]

    for search_dir in search_dirs:
        for img in search_dir.glob("*.png"):
            if "封面" in img.name and not cover_image:
                cover_image = img
            elif (
                "素材" in img.name or "配图" in img.name
            ) and img not in all_content_images:
                all_content_images.append(img)

    # 按H2标题顺序排列图片
    def normalize(s):
        """去掉标点符号用于匹配"""
        return re.sub(r"[，。、！？：；" "''（）\s\u3000]", "", s)

    def get_image_order(img_path, titles):
        """根据图片名匹配H2标题顺序"""
        # 先尝试提取数字序号（素材1、素材2...）
        match = re.search(r"[素材配图](\d+)", img_path.stem)
        if match:
            return int(match.group(1))
        # 否则用标题关键词匹配
        img_name = normalize(
            img_path.stem.replace("素材-", "")
            .replace("素材", "")
            .replace("配图-", "")
            .replace("配图", "")
        )
        for i, title in enumerate(titles):
            title_norm = normalize(title)
            # 完整匹配或后4字匹配
            if img_name in title_norm or title_norm in img_name:
                return i + 1
            if len(img_name) >= 4 and img_name[-4:] in title_norm:
                return i + 1
        return 999

    content_images = sorted(
        all_content_images, key=lambda x: get_image_order(x, h2_titles)
    )

    if not cover_image:
        print("❌ 未找到封面图片")
        return False

    # 读取摘要
    digest = ""
    digest_file = project_path / "摘要.md"
    if digest_file.exists():
        digest = digest_file.read_text(encoding="utf-8").strip()
        digest_len = len(digest)
        if digest_len > 120:
            print(f"❌ 摘要超过120字限制: 当前 {digest_len} 字")
            print(f"   摘要内容: {digest}")
            return False
        print(f"✓ 读取摘要 ({digest_len}字): {digest[:50]}...")

    # 构建发布命令
    publisher_script = skills_dir / "wechat-publisher" / "scripts" / "publish.py"

    cmd = [
        "python3",
        str(publisher_script),
        str(html_file),
        str(cover_image),
    ]

    if digest:
        cmd.extend(["--digest", digest])

    if content_images:
        cmd.append("--content-images")
        cmd.extend([str(img) for img in content_images])

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"❌ 发布失败: {result.stderr}")
        return False

    print(result.stdout)
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 publish.py <项目文件夹>")
        print("示例: python3 publish.py 草稿文章/2026-01-20-主题名称")
        sys.exit(1)

    success = publish_article(sys.argv[1])
    sys.exit(0 if success else 1)
