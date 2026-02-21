#!/usr/bin/env python3
"""从文章链接提取信息"""

import re
import requests

url = "https://mp.weixin.qq.com/s/O-mRoRmSOAz3LaFdKSdHDA"

# 获取文章页面
resp = requests.get(url)
resp.encoding = 'utf-8'
html = resp.text

# 尝试提取 msg_data_id 相关信息
# 在页面源码中查找可能的 ID
patterns = [
    r'var msg_id = "(\d+)"',
    r'var idx = "(\d+)"',
    r'var appmsgid = "(\d+)"',
    r'msg_data_id["\s:=]+([^"&\s]+)',
]

print("从文章页面提取的信息：\n")
print("=" * 60)

for pattern in patterns:
    matches = re.findall(pattern, html)
    if matches:
        print(f"{pattern}: {matches}")

# 提取 __biz, mid, idx 参数（这些可能用于评论API）
biz_match = re.search(r'var biz = "([^"]+)"', html)
mid_match = re.search(r'var mid = "(\d+)"', html)
idx_match = re.search(r'var idx = "(\d+)"', html)

if biz_match and mid_match:
    print(f"\n提取到的参数：")
    print(f"__biz: {biz_match.group(1)}")
    print(f"mid: {mid_match.group(1)}")
    if idx_match:
        print(f"idx: {idx_match.group(1)}")
    
    # 尝试构造 msg_data_id
    # 根据微信API文档，msg_data_id 通常就是 mid
    msg_data_id = mid_match.group(1)
    print(f"\n推测的 msg_data_id: {msg_data_id}")
    print("=" * 60)
else:
    print("\n未能提取到必要参数")

