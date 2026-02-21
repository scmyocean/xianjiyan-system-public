#!/usr/bin/env python3
"""测试微信 API 返回的数据结构"""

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
data = {"offset": 0, "count": 3, "no_content": 1}  # 不获取 content，减少数据量
resp = requests.post(list_url, json=data)
resp.encoding = 'utf-8'
result = resp.json()

if result.get("errcode", 0) != 0:
    print(f"❌ 错误: {result}")
    sys.exit(1)

print(f"总共 {result.get('total_count')} 篇文章\n")
print("=" * 60)

# 打印前3篇文章的完整结构
for idx, item in enumerate(result.get("item", [])[:3], 1):
    print(f"\n第 {idx} 篇文章的完整数据结构：")
    print(json.dumps(item, ensure_ascii=False, indent=2))
    print("=" * 60)
