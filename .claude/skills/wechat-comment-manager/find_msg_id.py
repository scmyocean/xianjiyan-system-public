#!/usr/bin/env python3
"""通过文章URL查找对应的msg_data_id"""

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

target_url = "https://mp.weixin.qq.com/s/O-mRoRmSOAz3LaFdKSdHDA"

# 获取 access_token
token_url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={appid}&secret={appsecret}"
token_resp = requests.get(token_url).json()
token = token_resp.get("access_token")

print(f"✓ 获取 token 成功\n")

# 获取文章列表（包含完整内容）
list_url = f"https://api.weixin.qq.com/cgi-bin/freepublish/batchget?access_token={token}"
data = {"offset": 0, "count": 20, "no_content": 0}
resp = requests.post(list_url, json=data)
resp.encoding = 'utf-8'
result = resp.json()

if result.get("errcode", 0) != 0:
    print(f"❌ 错误: {result}")
    sys.exit(1)

print(f"正在查找匹配的文章...\n")

# 查找URL匹配的文章
for item in result.get("item", []):
    news_item = item.get("content", {}).get("news_item", [{}])[0]
    article_url = news_item.get("url", "")
    title = news_item.get("title", "")
    
    # 检查URL是否匹配（比较短链接的最后部分）
    if "O-mRoRmSOAz3LaFdKSdHDA" in article_url or target_url in article_url:
        print(f"✓ 找到匹配的文章！\n")
        print(f"标题: {title}")
        print(f"URL: {article_url}")
        print(f"\narticle_id: {item.get('article_id')}")
        
        # 尝试从content中提取msg_data_id
        content_obj = item.get("content", {})
        print(f"\ncontent 对象的所有字段：")
        for key in content_obj.keys():
            if key != "news_item":
                print(f"  {key}: {content_obj.get(key)}")
        
        sys.exit(0)

print("❌ 未找到匹配的文章")
print("可能原因：")
print("1. 文章不在最近20篇中")
print("2. URL格式不匹配")
