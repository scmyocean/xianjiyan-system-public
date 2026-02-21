#!/usr/bin/env python3
"""
微信公众号发布工具
将文章发布到微信公众号草稿箱
"""

import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# 禁用代理
os.environ["NO_PROXY"] = "*"
for key in ["HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"]:
    os.environ.pop(key, None)

# 配置重试策略
retry_strategy = Retry(
    total=3,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
)
adapter = HTTPAdapter(max_retries=retry_strategy)
session = requests.Session()
session.mount("https://", adapter)
session.mount("http://", adapter)


class WeChatPublisher:
    def __init__(self, appid, appsecret):
        self.appid = appid
        self.appsecret = appsecret
        self.token = None
        self.token_expires = None
        self.cache_file = Path(__file__).parent / ".token_cache"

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
        resp = session.get(url).json()

        if "access_token" not in resp:
            raise Exception(f"获取 token 失败: {resp}")

        token = resp["access_token"]
        expires = datetime.now() + timedelta(seconds=7000)

        # 保存缓存
        self.cache_file.write_text(
            json.dumps({"token": token, "expires": expires.isoformat()})
        )

        print("✓ access_token 获取成功")
        return token

    def upload_image(self, image_path):
        """上传图片素材,返回media_id和url"""
        print(f"→ 上传图片: {Path(image_path).name}")
        token = self.get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={token}&type=image"

        with open(image_path, "rb") as f:
            files = {"media": (Path(image_path).name, f, "image/jpeg")}
            resp = session.post(url, files=files).json()

        if "media_id" not in resp:
            raise Exception(f"上传图片失败: {resp}")

        print(f"✓ 图片上传成功: {resp['media_id']}")
        return {"media_id": resp["media_id"], "url": resp.get("url", "")}

    def add_draft(self, title, content, thumb_media_id, digest=""):
        """新增草稿"""
        print(f"→ 创建草稿: {title}")
        token = self.get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={token}"

        data = {
            "articles": [
                {
                    "title": title,
                    "author": "",
                    "digest": digest[:120] if digest else "",
                    "content": content,
                    "content_source_url": "",
                    "thumb_media_id": thumb_media_id,
                    "need_open_comment": 1,
                    "only_fans_can_comment": 0,
                }
            ]
        }

        resp = session.post(
            url,
            data=json.dumps(data, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json; charset=utf-8"},
        ).json()

        if resp.get("errcode", 0) != 0:
            raise Exception(f"创建草稿失败: {resp}")

        print(f"✓ 草稿创建成功: {resp['media_id']}")
        return resp["media_id"]


def load_env():
    """加载环境变量"""
    env_file = Path(__file__).parent.parent / ".env"
    if not env_file.exists():
        raise Exception("未找到 .env 文件，请先配置 WECHAT_APPID 和 WECHAT_APPSECRET")

    env = {}
    for line in env_file.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip()

    return env


def get_first_title(article_dir):
    """从标题推荐文件读取第一个推荐标题"""
    title_file = Path(article_dir) / "标题推荐.md"
    if not title_file.exists():
        return None

    content = title_file.read_text(encoding="utf-8")
    # 查找第一个推荐标题(🥇后的第一个标题)
    import re

    match = re.search(r"🥇[^#]*?\d+\.\s*\*\*(.+?)\*\*", content, re.DOTALL)
    if match:
        title = match.group(1).strip()
        # 去掉书名号《》
        title = title.replace("《", "").replace("》", "")
        return title
    return None


def publish_article(html_path, image_path, title=None, digest="", content_images=None):
    """发布文章到草稿箱"""
    print("\n" + "=" * 50)
    print("微信公众号发布工具")
    print("=" * 50 + "\n")

    # 加载配置
    env = load_env()
    appid = env.get("WECHAT_APPID")
    appsecret = env.get("WECHAT_APPSECRET")

    if not appid or not appsecret:
        raise Exception("请在 .env 文件中配置 WECHAT_APPID 和 WECHAT_APPSECRET")

    # 自动读取标题(如果未提供)
    if not title:
        article_dir = Path(html_path).parent
        title = get_first_title(article_dir)
        if title:
            print(f"✓ 自动读取标题: {title}")
        else:
            raise Exception("未提供标题且无法从标题推荐文件读取")

    # 读取 HTML 内容
    print(f"→ 读取文章: {html_path}")
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()

    # 提取body内容
    import re

    body_match = re.search(r"<body[^>]*>(.*?)</body>", content, re.DOTALL)
    if body_match:
        content = body_match.group(1).strip()

    print(f"✓ 文章读取成功 ({len(content)} 字符)")

    # 初始化发布器
    publisher = WeChatPublisher(appid, appsecret)

    # 上传封面图片
    thumb_result = publisher.upload_image(image_path)
    thumb_media_id = thumb_result["media_id"]

    # 判断是否为朋友圈素材包（根据文件夹名称）
    is_moments_material = "朋友圈" in str(Path(html_path).parent.name)

    # 将封面图也插入正文（header之后、正文之前）
    thumb_url = thumb_result.get("url", "")
    if thumb_url:
        import re as _re

        thumb_img_tag = f'<img src="{thumb_url}" style="width:100%;height:auto;"/>'
        thumb_img_html = (
            f'<p style="text-align:center;margin:20px 0;">{thumb_img_tag}</p>'
        )
        header_match = _re.search(r"设为星标.*?</div>", content, _re.DOTALL)
        if header_match:
            insert_pos = header_match.end()
        else:
            first_p = _re.search(r"<p[\s>]", content)
            insert_pos = first_p.start() if first_p else 0
        content = content[:insert_pos] + thumb_img_html + content[insert_pos:]
        print("✓ 封面图已插入正文")

    # 上传内容插图并插入到文章中
    if content_images:
        if is_moments_material:
            # 朋友圈素材包：插入到下一个<h2>之前（每个素材的末尾）
            h2_starts = [m.start() for m in re.finditer(r"<h2", content)]

            for i, img_path in enumerate(content_images):
                if Path(img_path).exists():
                    img_result = publisher.upload_image(img_path)
                    img_url = img_result["url"]
                    if img_url:
                        img_tag = (
                            f'<img src="{img_url}" style="width:100%;height:auto;"/>'
                        )

                        # 找到插入位置
                        if i + 1 < len(h2_starts):
                            # 下一个<h2>之前
                            insert_pos = h2_starts[i + 1]
                        else:
                            # 最后一张图片插入到 —END— 之前
                            end_match = re.search(r"<p[^>]*>—END—</p>", content)
                            if not end_match:
                                end_match = re.search(r"—END—", content)
                            insert_pos = (
                                end_match.start() if end_match else len(content)
                            )

                        content = (
                            content[:insert_pos]
                            + f'<p style="text-align:center;margin:20px 0;">{img_tag}</p>'
                            + content[insert_pos:]
                        )

                        # 更新后续h2位置
                        offset = len(
                            f'<p style="text-align:center;margin:20px 0;">{img_tag}</p>'
                        )
                        h2_starts = [
                            p + offset if p >= insert_pos else p for p in h2_starts
                        ]
        else:
            # 普通文章：封面图已插入header后，内容图依次插到对应<h2>标题前面
            # 第1张内容图→第2个h2前，第2张→第3个h2前...（第1个h2前已有封面图）
            h2_starts = [m.start() for m in re.finditer(r"<h2", content)]

            for i, img_path in enumerate(content_images):
                if not Path(img_path).exists():
                    continue
                img_result = publisher.upload_image(img_path)
                img_url = img_result["url"]
                if not img_url:
                    continue

                img_tag = f'<img src="{img_url}" style="width:100%;height:auto;"/>'
                img_html = f'<p style="text-align:center;margin:20px 0;">{img_tag}</p>'

                # 内容图从第2个h2开始插入（i=0对应h2_starts[1]）
                h2_idx = i + 1
                if h2_idx < len(h2_starts):
                    insert_pos = h2_starts[h2_idx]
                else:
                    # 没有更多h2，插到 —END— 之前
                    end_match = re.search(r"<p[^>]*>—END—</p>", content)
                    if not end_match:
                        end_match = re.search(r"—END—", content)
                    insert_pos = end_match.start() if end_match else len(content)

                content = content[:insert_pos] + img_html + content[insert_pos:]

                # 更新后续h2位置
                offset = len(img_html)
                h2_starts = [p + offset if p >= insert_pos else p for p in h2_starts]

    # 创建草稿
    media_id = publisher.add_draft(title, content, thumb_media_id, digest)

    print("\n" + "=" * 50)
    print("✅ 发布成功！")
    print(f"草稿 ID: {media_id}")
    print("请登录公众号后台查看草稿")
    print("=" * 50 + "\n")

    return media_id


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="微信公众号发布工具")
    parser.add_argument("html_path", help="HTML文件路径")
    parser.add_argument("image_path", help="封面图片路径")
    parser.add_argument("--title", help="文章标题（可选，默认从标题推荐文件读取）")
    parser.add_argument("--digest", default="", help="文章摘要（可选）")
    parser.add_argument("--content-images", nargs="+", help="内容配图路径列表")

    args = parser.parse_args()

    try:
        publish_article(
            args.html_path,
            args.image_path,
            args.title,
            args.digest,
            args.content_images,
        )
    except Exception as e:
        print(f"\n❌ 错误: {e}\n")
        sys.exit(1)
