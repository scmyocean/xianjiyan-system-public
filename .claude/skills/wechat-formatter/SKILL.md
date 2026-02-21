---
name: wechat-formatter
description: 微信公众号文章格式化工具。将 Markdown 转换为带 Nikkei 主题样式的 HTML，自动添加头部引导和尾部互动。使用场景：(1) 格式化普通公众号文章，(2) 格式化朋友圈素材包，(3) 发布前的文章排版。
---

# 微信公众号格式化 Skill

将 Markdown 文章转换为带 Nikkei 主题样式的 HTML，自动添加头部引导和尾部互动。

## 功能

- Markdown 转 HTML
- 应用 Nikkei 日経主题样式
- 自动添加头部引导(设星标提醒)
- 自动添加尾部互动(个人介绍+行动引导)
- 内联 CSS 样式
- 支持本地图片转 Base64

## 使用方法

### 命令行调用

```bash
python3 scripts/format.py <Markdown文件路径> [输出路径]
```

示例:
```bash
python3 scripts/format.py "草稿文章/2026-01-20-测试/文章正文.md"
# 输出: 草稿文章/2026-01-20-测试/格式化文章.html

python3 scripts/format.py "草稿文章/2026-01-20-测试/文章正文.md" "草稿文章/2026-01-20-测试/formatted.html"
```

### 自然语言调用

```
格式化这篇文章: 草稿文章/2026-01-20-测试/文章正文.md
将文章格式化为公众号格式
```

## 输出内容

生成的 HTML 包含:
1. **头部引导** - 设星标提醒(header.html)
2. **文章正文** - Nikkei 主题样式
3. **尾部互动** - 个人介绍+行动引导(footer.html)

## 自定义头尾

编辑以下文件自定义内容:
- `header.html` - 头部引导
- `footer.html` - 尾部互动

## 样式特点

- Nikkei 日経主题: 简洁、专业、信息密集
- 品牌色: #c41230(日経红)
- 字体: 日文无衬线字体栈
- 紧凑排版,适合商业内容

## 注意事项

- 输出 HTML 适用于微信公众号
- 样式已内联,无需外部 CSS
- 图片自动转 Base64 嵌入
