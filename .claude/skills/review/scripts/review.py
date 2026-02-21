#!/usr/bin/env python3
"""
AI审校工具 - 三遍审校流程
执行：内容审校 → 风格审校 → 去AI味审校
"""

import sys
from pathlib import Path


def review_article(article_path):
    """执行三遍审校流程"""
    article_path = Path(article_path)

    if not article_path.exists():
        print(f"❌ 文件不存在: {article_path}")
        return False

    # 读取文章内容
    with open(article_path, "r", encoding="utf-8") as f:
        content = f.read()

    print("=" * 60)
    print("🔍 AI审校工具 - 三遍审校流程")
    print("=" * 60)
    print(f"\n📄 文章路径: {article_path}")
    print(f"📊 字数统计: {len(content)} 字符\n")

    print("=" * 60)
    print("第一遍：内容审校")
    print("=" * 60)
    print("\n检查项目：")
    print("  □ 核心信息是否准确？数据是否可验证？")
    print("  □ 逻辑是否清晰？结构是否完整？")
    print("  □ 案例是否真实？是否有细节支撑？")
    print("  □ 是否解决用户实际问题？方法是否可操作？")
    print("\n⚠️  请 Claude 根据以上检查项目审校文章内容")

    print("\n" + "=" * 60)
    print("第二遍：风格审校")
    print("=" * 60)
    print("\n检查项目：")
    print("  □ 是否符合先机眼风格？")
    print("  □ 语言是否口语化、接地气？")
    print("  □ 是否多用短句（15-25字）？")
    print("  □ 是否有强烈对比和冲突感？")
    print("  □ 数据是否具体量化？")
    print("\n⚠️  请 Claude 根据《先机眼风格指南》审校文章风格")

    print("\n" + "=" * 60)
    print("第三遍：去AI味审校")
    print("=" * 60)
    print("\n检查项目：")
    print("  □ 有无 AI 典型句式？（'值得注意的是'、'综上所述'等）")
    print("  □ 句式是否单调？（长短句是否结合？）")
    print("  □ 词汇是否鲜活？（动词是否足够？有无生动表达？）")
    print("  □ 过渡是否自然？（有无'首先/其次/总之'？）")
    print("  □ 是否有个性化视角？（情感、细节、第一人称）")
    print("  □ 节奏是否张弛有度？（避免平铺直叙）")
    print("\n⚠️  请 Claude 使用《去AI味提示词》执行深度审校")
    print("\n目标：AI 检测率 <20%")

    print("\n" + "=" * 60)
    print("✅ 审校流程说明完成")
    print("=" * 60)
    print("\n📝 下一步：")
    print("  1. Claude 将根据以上三个检查清单逐一审校文章")
    print("  2. 输出审校报告，标注需要修改的地方")
    print("  3. 提供修改后的文章版本")
    print("  4. 确认 AI 检测率是否达标 (<30%)")

    return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python3 review.py <文章路径>")
        print("示例: python3 review.py '草稿文章/2026-01-20-主题/文章正文.md'")
        sys.exit(1)

    article_path = sys.argv[1]
    success = review_article(article_path)
    sys.exit(0 if success else 1)
