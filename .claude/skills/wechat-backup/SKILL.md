---
name: wechat-backup
description: 微信公众号文章备份工具。从微信公众号下载已发布的文章到本地，自动转换为 Markdown 格式并下载图片。核对本地已有文章避免重复下载。使用场景：(1) 备份已发布文章，(2) 批量下载历史文章，(3) 文章归档管理。
---

# WeChat Backup Skill

从微信公众号下载已发布文章到本地的备份工具。

## 功能

1. **获取文章列表** - 使用 `freepublish/batchget` API
2. **获取文章详情** - 使用 `freepublish/getarticle` API
3. **HTML 转 Markdown** - 自动转换为 Markdown 格式
4. **下载图片** - 下载文章中的所有图片到本地
5. **智能去重** - 核对本地已有文章，避免重复下载

## 使用方法

### 基本用法

```bash
python3 scripts/backup.py
```

### 指定输出目录

```bash
python3 scripts/backup.py --output 已发布
```

### 限制备份数量

```bash
python3 scripts/backup.py --limit 10
```

### 保存 HTML 原始文件

默认只保存 Markdown 格式。如需同时保存 HTML 原始文件：

```bash
python3 scripts/backup.py --save-html
```

## 输出结构

```
已发布/
├── 202601/                    # 按年月分类
│   └── 图文/                  # 图文消息
│       ├── 20260118-文章标题1/
│       │   ├── 文章正文.md
│       │   ├── 原始内容.html（使用 --save-html 时）
│       │   ├── metadata.json
│       │   └── images/
│       │       ├── image_1.jpg
│       │       └── image_2.png
│       └── 20260119-文章标题2/
│           └── ...
└── 202512/
    └── 图文/
        └── ...
```

## 环境配置

### 1. 安装依赖

```bash
cd .claude/skills/wechat-backup
pip3 install -r requirements.txt
```

### 2. 配置 .env

```
WECHAT_APPID=wxXXXXXXXXXXXXXXXX
WECHAT_APPSECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

配置方法参考 `wechat-publisher` skill。

## 工作流程

1. **获取文章列表** - 从微信 API 获取已发布图文
2. **检查本地** - 根据日期和标题检查文章是否已存在
3. **下载新文章** - 仅下载本地不存在的文章
4. **转换格式** - HTML 转 Markdown
5. **下载图片** - 提取并下载所有图片
6. **保存元数据** - 保存文章标题、摘要、发布时间等信息
7. **按月归档** - 自动按年月（YYYYMM）分类存储

## 注意事项

- ⚠️ **API 权限**：从 2025 年 7 月起，个人主体账号、企业主体未认证账号将失去接口权限
- ⚠️ **IP 白名单**：确保 IP 已添加到微信公众号白名单
- ⚠️ **API 限制**：注意 API 调用频率限制
- ✅ **去重机制**：已存在的文章会自动跳过，不会重复下载

## 元数据说明

每篇文章的 `metadata.json` 包含：

```json
{
  "title": "文章标题",
  "article_id": "文章ID",
  "article_type": "图文",
  "publish_time": "2026-01-18T10:00:00",
  "author": "作者",
  "digest": "文章摘要",
  "url": "文章链接"
}
```

**注意：** freepublish 接口只返回图文消息，不包括其他类型的消息。

## 故障排除

### 1. 获取 token 失败
- 检查 AppID 和 AppSecret 是否正确
- 检查 IP 是否在白名单中

### 2. 图片下载失败
- 部分图片可能因网络问题下载失败
- 脚本会继续处理其他图片，不会中断

### 3. HTML 转换问题
- 使用 html2text 库进行转换
- 保留图片和链接信息
