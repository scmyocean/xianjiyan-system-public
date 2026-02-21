#!/usr/bin/env python3
"""
微信公众号文章备份工具
从微信公众号下载已发布的文章到本地
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

import html2text
import requests
from dotenv import load_dotenv

# 加载环境变量
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)


class WeChatBackup:
    def __init__(self, appid, appsecret, output_dir, save_html=False):
        self.appid = appid
        self.appsecret = appsecret
        self.output_dir = Path(output_dir)
        self.save_html = save_html
        self.token = None
        self.cache_file = Path(__file__).parent / ".token_cache"

        # 初始化 HTML 转 Markdown 转换器
        self.h2t = html2text.HTML2Text()
        self.h2t.ignore_links = False
        self.h2t.ignore_images = False
        self.h2t.body_width = 0  # 不自动换行

    def get_access_token(self):
        """获取 access_token（带缓存）"""
        # 尝试从缓存读取
        if self.cache_file.exists():
            try:
                cache = json.loads(self.cache_file.read_text())
                expires = datetime.fromisoformat(cache["expires"])
                if datetime.now() < expires:
                    print("✓ 使用缓存的 access_token")
                    return cache["token"]
            except (KeyError, ValueError, json.JSONDecodeError):
                pass

        # 获取新 token
        print("→ 获取新的 access_token...")
        url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={self.appid}&secret={self.appsecret}"
        resp = requests.get(url).json()

        if "access_token" not in resp:
            raise Exception(f"获取 token 失败: {resp}")

        token = resp["access_token"]
        expires = datetime.now().timestamp() + 7000

        # 保存缓存
        self.cache_file.write_text(
            json.dumps(
                {"token": token, "expires": datetime.fromtimestamp(expires).isoformat()}
            )
        )

        print("✓ access_token 获取成功")
        return token

    def get_published_list(self, offset=0, count=20):
        """获取已发布文章列表"""
        token = self.get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/freepublish/batchget?access_token={token}"

        data = {"offset": offset, "count": count, "no_content": 0}
        resp = requests.post(url, json=data)
        resp.encoding = "utf-8"  # 强制设置编码
        result = resp.json()

        if result.get("errcode", 0) != 0:
            raise Exception(f"获取文章列表失败: {result}")

        return result

    def get_article_detail(self, article_id):
        """获取文章详细内容"""
        token = self.get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/freepublish/getarticle?access_token={token}"

        data = {"article_id": article_id}
        resp = requests.post(url, json=data)
        resp.encoding = "utf-8"  # 强制设置编码
        result = resp.json()

        if result.get("errcode", 0) != 0:
            raise Exception(f"获取文章详情失败: {result}")

        return result

    def download_image(self, url, save_path):
        """下载图片"""
        try:
            resp = requests.get(url, timeout=30)
            resp.raise_for_status()

            save_path.parent.mkdir(parents=True, exist_ok=True)
            save_path.write_bytes(resp.content)
            return True
        except Exception as e:
            print(f"  ⚠️  图片下载失败: {url} - {e}")
            return False

    def html_to_markdown(self, html_content, images_dir, article_dir):
        """将 HTML 转换为 Markdown，并下载图片"""
        # 确保 HTML 内容是正确的字符串类型
        if isinstance(html_content, bytes):
            html_content = html_content.decode("utf-8")

        # 提取所有图片 URL
        img_pattern = r'<img[^>]+src="([^"]+)"[^>]*>'
        images = re.findall(img_pattern, html_content)

        # 下载图片并替换 URL
        image_map = {}
        for idx, img_url in enumerate(images, 1):
            # 生成本地文件名
            ext = ".jpg"
            if ".png" in img_url:
                ext = ".png"
            elif ".gif" in img_url:
                ext = ".gif"

            local_filename = f"image_{idx}{ext}"
            local_path = images_dir / local_filename

            # 下载图片
            if self.download_image(img_url, local_path):
                # 使用相对路径
                relative_path = f"images/{local_filename}"
                image_map[img_url] = relative_path

        # 替换图片 URL
        for old_url, new_url in image_map.items():
            html_content = html_content.replace(old_url, new_url)

        # 转换为 Markdown
        markdown = self.h2t.handle(html_content)

        return markdown

    def sanitize_filename(self, filename):
        """清理文件名中的非法字符"""
        # 移除或替换非法字符
        filename = re.sub(r'[<>:"/\\|?*]', "", filename)
        # 限制长度
        if len(filename) > 100:
            filename = filename[:100]
        return filename

    def check_article_exists(self, article_title, publish_time, article_type="图文"):
        """检查文章是否已存在"""
        # 按年月分类
        publish_date = datetime.fromtimestamp(publish_time)
        year_month = publish_date.strftime("%Y%m")
        date_str = publish_date.strftime("%Y%m%d")

        # 生成文件夹名称
        safe_title = self.sanitize_filename(article_title)
        folder_name = f"{date_str}-{safe_title}"

        # 根据类型和年月创建路径
        type_dir = self.output_dir / year_month / article_type
        article_path = type_dir / folder_name

        return article_path.exists(), article_path

    def backup_article(self, item):
        """备份单篇文章"""
        article_id = item.get("article_id")

        # 获取文章详情
        print(f"\n→ 获取文章详情: {article_id}")
        detail = self.get_article_detail(article_id)

        news_item = detail.get("news_item", [{}])[0]
        title = news_item.get("title", "未命名文章")
        content = news_item.get("content", "")
        publish_time = item.get("update_time", 0)

        # freepublish 接口只返回图文消息
        article_type = "图文"

        # 检查是否已存在
        exists, article_path = self.check_article_exists(
            title, publish_time, article_type
        )
        if exists:
            print(f"  ⏭️  文章已存在，跳过: {article_path.relative_to(self.output_dir)}")
            return False

        print(f"  📝 {title}")

        # 创建文章目录
        article_path.mkdir(parents=True, exist_ok=True)
        images_dir = article_path / "images"
        images_dir.mkdir(exist_ok=True)

        # 转换为 Markdown 并下载图片
        print(f"  → 转换为 Markdown 并下载图片...")
        markdown_content = self.html_to_markdown(content, images_dir, article_path)

        # 保存 Markdown 文件
        md_file = article_path / "文章正文.md"
        md_file.write_text(markdown_content, encoding="utf-8")

        # 保存 HTML 文件（如果启用）
        if self.save_html:
            html_file = article_path / "原始内容.html"
            html_file.write_text(content, encoding="utf-8")
            print(f"  → 已保存 HTML 文件")

        # 保存元数据
        metadata = {
            "title": title,
            "article_id": article_id,
            "article_type": article_type,
            "publish_time": datetime.fromtimestamp(publish_time).isoformat(),
            "author": news_item.get("author", ""),
            "digest": news_item.get("digest", ""),
            "url": news_item.get("url", ""),
        }

        metadata_file = article_path / "metadata.json"
        metadata_file.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        print(f"  ✅ 备份完成: {article_path.relative_to(self.output_dir)}")
        return True

    def backup_all(self, limit=None):
        """备份所有文章"""
        print("\n" + "=" * 50)
        print("微信公众号文章备份工具")
        print("=" * 50 + "\n")

        offset = 0
        count = 20
        total_backed_up = 0
        total_skipped = 0

        while True:
            print(f"\n→ 获取文章列表 (offset={offset}, count={count})...")
            result = self.get_published_list(offset, count)

            items = result.get("item", [])
            total_count = result.get("total_count", 0)

            if not items:
                break

            print(f"✓ 获取到 {len(items)} 篇文章 (总共 {total_count} 篇)")

            for item in items:
                try:
                    backed_up = self.backup_article(item)
                    if backed_up:
                        total_backed_up += 1
                    else:
                        total_skipped += 1

                    # 检查是否达到限制
                    if limit and total_backed_up >= limit:
                        print(f"\n已达到备份限制 ({limit} 篇)，停止备份")
                        return total_backed_up, total_skipped

                except Exception as e:
                    print(f"  ❌ 备份失败: {e}")
                    continue

            offset += count

            # 检查是否还有更多文章
            if offset >= total_count:
                break

        return total_backed_up, total_skipped


def main():
    import argparse

    parser = argparse.ArgumentParser(description="微信公众号文章备份工具")
    parser.add_argument("--output", default="已发布", help="输出目录（默认：已发布）")
    parser.add_argument("--limit", type=int, help="限制备份数量")
    parser.add_argument(
        "--save-html", action="store_true", help="同时保存 HTML 原始文件（默认：否）"
    )

    args = parser.parse_args()

    # 读取配置
    appid = os.getenv("WECHAT_APPID")
    appsecret = os.getenv("WECHAT_APPSECRET")

    if not appid or not appsecret:
        print("❌ 错误：未找到 WECHAT_APPID 或 WECHAT_APPSECRET")
        print("请在 .env 文件中配置")
        sys.exit(1)

    # 创建备份实例
    backup = WeChatBackup(appid, appsecret, args.output, save_html=args.save_html)

    try:
        backed_up, skipped = backup.backup_all(args.limit)

        print("\n" + "=" * 50)
        print("✅ 备份完成！")
        print("=" * 50)
        print(f"📊 统计:")
        print(f"   - 新备份: {backed_up} 篇")
        print(f"   - 已跳过: {skipped} 篇")
        print(f"   - 输出目录: {backup.output_dir}")

    except Exception as e:
        print(f"\n❌ 备份失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
