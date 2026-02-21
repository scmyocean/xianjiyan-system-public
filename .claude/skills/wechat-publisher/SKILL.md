---
name: wechat-publisher
description: 微信公众号发布工具，将文章发布到草稿箱。支持上传封面图和内容图片，自动插入图片到文章中。使用场景：(1) 发布普通公众号文章，(2) 发布朋友圈素材包，(3) 批量上传图片素材。
---

# WeChat Publisher Skill

将文章发布到微信公众号草稿箱的工具。

## 使用方法

```bash
python3 scripts/publish.py <HTML文件> <封面图> [选项]
```

### 参数说明

| 参数 | 说明 |
|------|------|
| html_path | HTML 文件路径（必需） |
| image_path | 封面图片路径（必需） |
| --title | 文章标题（可选，默认从标题推荐读取） |
| --digest | 文章摘要（可选） |
| --content-images | 内容配图路径列表 |

### 示例

```bash
python3 scripts/publish.py \
  "草稿文章/项目/格式化文章.html" \
  "草稿文章/项目/images/封面.png" \
  --title "文章标题" \
  --digest "文章摘要" \
  --content-images "images/配图1.png" "images/配图2.png"
```

## 环境配置

编辑 `.env` 文件：

```
WECHAT_APPID=wxXXXXXXXXXXXXXXXX
WECHAT_APPSECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

详细配置指南见 `references/CONFIG.md`。

## 注意事项

- 确保 IP 已添加到微信公众号白名单
- 图片格式支持 jpg/png，大小不超过 2MB
- 摘要长度不超过 120 字
- API 有每日调用次数限制
