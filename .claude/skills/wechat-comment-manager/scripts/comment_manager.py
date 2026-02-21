#!/usr/bin/env python3
"""
微信公众号评论管理工具
管理文章评论：查看、回复、删除、精选
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

import requests
from dotenv import load_dotenv

# 加载环境变量
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)


class CommentManager:
    def __init__(self, appid, appsecret):
        self.appid = appid
        self.appsecret = appsecret
        self.token = None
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

    def list_comments(self, msg_data_id, index=None, begin=0, count=50, type=0):
        """
        查看指定文章的评论数据

        Args:
            msg_data_id: 群发返回的msg_data_id
            index: 多图文时，用来指定第几篇图文，从0开始，不带默认返回该msg_data_id的第一篇图文
            begin: 起始位置
            count: 获取数量（最多50）
            type: type=0 普通评论&精选评论，type=1 普通评论，type=2 精选评论
        """
        token = self.get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/comment/list?access_token={token}"

        data = {
            "msg_data_id": msg_data_id,
            "begin": begin,
            "count": count,
            "type": type,
        }

        if index is not None:
            data["index"] = index

        resp = requests.post(url, json=data)
        resp.encoding = "utf-8"
        result = resp.json()

        if result.get("errcode", 0) != 0:
            raise Exception(f"获取评论失败: {result}")

        return result

    def reply_comment(self, msg_data_id, index, user_comment_id, content):
        """
        回复评论

        Args:
            msg_data_id: 群发返回的msg_data_id
            index: 多图文时，用来指定第几篇图文，从0开始
            user_comment_id: 用户评论id
            content: 回复内容
        """
        token = self.get_access_token()
        url = (
            f"https://api.weixin.qq.com/cgi-bin/comment/reply/add?access_token={token}"
        )

        data = {
            "msg_data_id": msg_data_id,
            "index": index,
            "user_comment_id": user_comment_id,
            "content": content,
        }

        resp = requests.post(url, json=data)
        resp.encoding = "utf-8"
        result = resp.json()

        if result.get("errcode", 0) != 0:
            raise Exception(f"回复评论失败: {result}")

        return result

    def delete_comment(self, msg_data_id, index, user_comment_id):
        """
        删除评论

        Args:
            msg_data_id: 群发返回的msg_data_id
            index: 多图文时，用来指定第几篇图文，从0开始
            user_comment_id: 用户评论id
        """
        token = self.get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/comment/delete?access_token={token}"

        data = {
            "msg_data_id": msg_data_id,
            "index": index,
            "user_comment_id": user_comment_id,
        }

        resp = requests.post(url, json=data)
        resp.encoding = "utf-8"
        result = resp.json()

        if result.get("errcode", 0) != 0:
            raise Exception(f"删除评论失败: {result}")

        return result

    def mark_elect(self, msg_data_id, index, user_comment_id):
        """
        标记评论为精选

        Args:
            msg_data_id: 群发返回的msg_data_id
            index: 多图文时，用来指定第几篇图文，从0开始
            user_comment_id: 用户评论id
        """
        token = self.get_access_token()
        url = (
            f"https://api.weixin.qq.com/cgi-bin/comment/markelect?access_token={token}"
        )

        data = {
            "msg_data_id": msg_data_id,
            "index": index,
            "user_comment_id": user_comment_id,
        }

        resp = requests.post(url, json=data)
        resp.encoding = "utf-8"
        result = resp.json()

        if result.get("errcode", 0) != 0:
            raise Exception(f"标记精选失败: {result}")

        return result

    def unmark_elect(self, msg_data_id, index, user_comment_id):
        """
        取消精选评论

        Args:
            msg_data_id: 群发返回的msg_data_id
            index: 多图文时，用来指定第几篇图文，从0开始
            user_comment_id: 用户评论id
        """
        token = self.get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/comment/unmarkelect?access_token={token}"

        data = {
            "msg_data_id": msg_data_id,
            "index": index,
            "user_comment_id": user_comment_id,
        }

        resp = requests.post(url, json=data)
        resp.encoding = "utf-8"
        result = resp.json()

        if result.get("errcode", 0) != 0:
            raise Exception(f"取消精选失败: {result}")

        return result

    def open_comment(self, msg_data_id, index=None):
        """
        打开已群发文章评论

        Args:
            msg_data_id: 群发返回的msg_data_id
            index: 多图文时，用来指定第几篇图文，从0开始，不带默认操作该msg_data_id的第一篇图文
        """
        token = self.get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/comment/open?access_token={token}"

        data = {"msg_data_id": msg_data_id}
        if index is not None:
            data["index"] = index

        resp = requests.post(url, json=data)
        resp.encoding = "utf-8"
        result = resp.json()

        if result.get("errcode", 0) != 0:
            raise Exception(f"打开评论失败: {result}")

        return result

    def close_comment(self, msg_data_id, index=None):
        """
        关闭已群发文章评论

        Args:
            msg_data_id: 群发返回的msg_data_id
            index: 多图文时，用来指定第几篇图文，从0开始，不带默认操作该msg_data_id的第一篇图文
        """
        token = self.get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/comment/close?access_token={token}"

        data = {"msg_data_id": msg_data_id}
        if index is not None:
            data["index"] = index

        resp = requests.post(url, json=data)
        resp.encoding = "utf-8"
        result = resp.json()

        if result.get("errcode", 0) != 0:
            raise Exception(f"关闭评论失败: {result}")

        return result

    def display_comments(self, comments_data):
        """格式化显示评论列表"""
        total = comments_data.get("total", 0)
        comments = comments_data.get("comment", [])

        print(f"\n共有 {total} 条评论\n")
        print("=" * 80)

        for idx, comment in enumerate(comments, 1):
            user_comment_id = comment.get("user_comment_id")
            content = comment.get("content")
            create_time = datetime.fromtimestamp(comment.get("create_time", 0))
            is_elect = "⭐ 精选" if comment.get("is_elect") == 1 else ""

            # 回复内容
            reply_content = comment.get("reply", {}).get("content", "")
            reply_time = comment.get("reply", {}).get("create_time", 0)

            print(f"\n【评论 {idx}】 ID: {user_comment_id} {is_elect}")
            print(f"时间: {create_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"内容: {content}")

            if reply_content:
                reply_time_str = datetime.fromtimestamp(reply_time).strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
                print(f"  └─ 回复: {reply_content} ({reply_time_str})")

            print("-" * 80)


def main():
    import argparse

    parser = argparse.ArgumentParser(description="微信公众号评论管理工具")
    parser.add_argument(
        "action",
        choices=["list", "reply", "delete", "elect", "unelect", "open", "close"],
        help="操作类型",
    )
    parser.add_argument("--msg-id", required=True, help="文章的 msg_data_id")
    parser.add_argument("--index", type=int, default=0, help="多图文时的索引（默认0）")
    parser.add_argument(
        "--comment-id", type=int, help="评论ID（用于回复、删除、精选操作）"
    )
    parser.add_argument("--content", help="回复内容")
    parser.add_argument(
        "--template", help="使用回复模板（可选：thanks, welcome, custom）"
    )
    parser.add_argument("--begin", type=int, default=0, help="起始位置（默认0）")
    parser.add_argument("--count", type=int, default=50, help="获取数量（默认50）")
    parser.add_argument(
        "--type", type=int, default=0, help="评论类型：0=全部，1=普通，2=精选（默认0）"
    )

    args = parser.parse_args()

    # 读取配置
    appid = os.getenv("WECHAT_APPID")
    appsecret = os.getenv("WECHAT_APPSECRET")

    if not appid or not appsecret:
        print("❌ 错误：未找到 WECHAT_APPID 或 WECHAT_APPSECRET")
        print("请在 .env 文件中配置")
        sys.exit(1)

    # 创建管理器实例
    manager = CommentManager(appid, appsecret)

    try:
        if args.action == "list":
            # 查看评论列表
            print(f"\n→ 获取文章评论列表 (msg_id={args.msg_id}, index={args.index})...")
            result = manager.list_comments(
                args.msg_id, args.index, args.begin, args.count, args.type
            )
            manager.display_comments(result)

        elif args.action == "reply":
            # 回复评论
            if not args.comment_id:
                print("❌ 错误：回复评论需要指定 --comment-id")
                sys.exit(1)

            # 处理回复内容
            content = args.content
            if args.template:
                templates = {
                    "thanks": "感谢您的留言！您的支持是我们前进的动力💪",
                    "welcome": "欢迎关注！有任何问题随时留言交流😊",
                    "custom": args.content or "感谢留言！",
                }
                content = templates.get(args.template, content)

            if not content:
                print("❌ 错误：回复评论需要指定 --content 或 --template")
                sys.exit(1)

            print(f"\n→ 回复评论 (comment_id={args.comment_id})...")
            print(f"回复内容: {content}")
            manager.reply_comment(args.msg_id, args.index, args.comment_id, content)
            print("✅ 回复成功！")

        elif args.action == "delete":
            # 删除评论
            if not args.comment_id:
                print("❌ 错误：删除评论需要指定 --comment-id")
                sys.exit(1)

            print(f"\n→ 删除评论 (comment_id={args.comment_id})...")
            manager.delete_comment(args.msg_id, args.index, args.comment_id)
            print("✅ 删除成功！")

        elif args.action == "elect":
            # 标记精选
            if not args.comment_id:
                print("❌ 错误：标记精选需要指定 --comment-id")
                sys.exit(1)

            print(f"\n→ 标记精选 (comment_id={args.comment_id})...")
            manager.mark_elect(args.msg_id, args.index, args.comment_id)
            print("✅ 标记成功！")

        elif args.action == "unelect":
            # 取消精选
            if not args.comment_id:
                print("❌ 错误：取消精选需要指定 --comment-id")
                sys.exit(1)

            print(f"\n→ 取消精选 (comment_id={args.comment_id})...")
            manager.unmark_elect(args.msg_id, args.index, args.comment_id)
            print("✅ 取消成功！")

        elif args.action == "open":
            # 打开评论
            print(f"\n→ 打开文章评论 (msg_id={args.msg_id})...")
            manager.open_comment(args.msg_id, args.index)
            print("✅ 评论已打开！")

        elif args.action == "close":
            # 关闭评论
            print(f"\n→ 关闭文章评论 (msg_id={args.msg_id})...")
            manager.close_comment(args.msg_id, args.index)
            print("✅ 评论已关闭！")

    except Exception as e:
        print(f"\n❌ 操作失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
