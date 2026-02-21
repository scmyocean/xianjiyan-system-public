#!/usr/bin/env python3
"""获取文章的 msg_data_id"""

import json
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

# 加载环境变量
env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)

appid = os.getenv("WECHAT_APPID")
appsecret = os.getenv("WECHAT_APPSECRET")

# 获取 access_token
token_url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={appid}&secret={appsecret}"
token_resp = requests.get(token_url).json()
token = token_resp.get("access_token")

print(f"✓ 获取 token 成功\n")

# 获取文章列表
list_url = f"https://api.weixin.qq.com/cgi-bin/freepublish/batchget?access_token={token}"
data = {"offset": 0, "count": 5, "no_content": 1}
resp = requests.post(list_url, json=data)
resp.encoding = 'utf-8'
result = resp.json()

if result.get("errcode", 0) != 0:
    print(f"❌ 错误: {result}")
    sys.exit(1)

print(f"最近发布的文章：\n")
print("=" * 80)

for idx, item in enumerate(result.get("item", [])[:5], 1):
    article_id = item.get("article_id")
    news_item = item.get("content", {}).get("news_item", [{}])[0]
    title = news_item.get("title", "")
    update_time = item.get("update_time", 0)
    
    print(f"\n{idx}. {title}")
    print(f"   article_id: {article_id}")
    print(f"   发布时间: {update_time}")
    print("-" * 80)

print("\n注意：article_id 不等于 msg_data_id")
print("msg_data_id 需要从群发接口返回值中获取")
print("或者使用微信公众号后台的文章链接中的参数")
