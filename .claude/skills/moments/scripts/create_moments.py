#!/usr/bin/env python3
"""
朋友圈素材包创建工具
自动创建项目文件夹和四件套文件
"""

import sys
from datetime import datetime
from pathlib import Path


def create_moments_project(topic):
    """创建朋友圈素材包项目"""
    # 生成项目文件夹名称
    date_str = datetime.now().strftime("%Y-%m-%d")
    project_name = f"朋友圈-{date_str}-{topic}"
    project_dir = Path("草稿文章") / project_name

    # 创建项目文件夹
    project_dir.mkdir(parents=True, exist_ok=True)
    print(f"✅ 创建项目文件夹: {project_dir}")

    # 创建四件套文件
    files = ["文章正文.md", "标题推荐.md", "配图建议.md", "摘要.md"]
    for filename in files:
        file_path = project_dir / filename
        if not file_path.exists():
            file_path.touch()
            print(f"✅ 创建文件: {filename}")

    print(f"\n📁 项目路径: {project_dir}")
    print("\n📝 下一步：")
    print("  1. 确定素材主题和数量（6-10条）")
    print("  2. 搜索个人素材库和知识库")
    print("  3. 创作素材内容")
    print("  4. 生成标题推荐（以'做保险发朋友圈'开头）")
    print("  5. 创建配图建议（3:4竖版，1728x2304）")
    print("  6. 撰写摘要（≤120字）")

    return str(project_dir)

    return str(project_dir)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 create_moments.py <主题名称>")
        print("示例: python3 create_moments.py 年金险话术第1期")
        sys.exit(1)

    topic = sys.argv[1]
    project_dir = create_moments_project(topic)
    print(f"\n✅ 朋友圈素材包项目创建完成: {project_dir}")
