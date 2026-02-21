---
name: wechat-comment-manager
description: 微信公众号评论管理工具。管理文章评论：查看评论列表、回复评论（支持模板）、删除评论、标记/取消精选、打开/关闭评论功能。使用场景：(1) 查看和管理文章评论，(2) 批量回复用户留言，(3) 精选优质评论，(4) 删除不当评论。
---

# WeChat Comment Manager Skill

微信公众号评论管理工具，提供完整的评论管理功能。

## 功能

1. **查看评论列表** - 获取指定文章的所有评论
2. **回复评论** - 回复用户评论（支持快捷模板）
3. **删除评论** - 删除不当评论
4. **标记精选** - 将优质评论标记为精选
5. **取消精选** - 取消精选标记
6. **打开评论** - 开启文章评论功能
7. **关闭评论** - 关闭文章评论功能

## 使用方法

### 1. 查看评论列表

```bash
python3 scripts/comment_manager.py list --msg-id <MSG_DATA_ID> --index 0
```

**参数说明：**
- `--msg-id`: 文章的 msg_data_id（必需）
- `--index`: 多图文时的索引，从0开始（默认0）
- `--begin`: 起始位置（默认0）
- `--count`: 获取数量，最多50（默认50）
- `--type`: 评论类型，0=全部，1=普通，2=精选（默认0）

**示例：**
```bash
# 查看第一篇图文的所有评论
python3 scripts/comment_manager.py list --msg-id 1000000001

# 查看第二篇图文的精选评论
python3 scripts/comment_manager.py list --msg-id 1000000001 --index 1 --type 2
```

### 2. 回复评论

```bash
python3 scripts/comment_manager.py reply --msg-id <MSG_DATA_ID> --comment-id <COMMENT_ID> --content "回复内容"
```

**使用快捷模板：**
```bash
# 感谢模板
python3 scripts/comment_manager.py reply --msg-id 1000000001 --comment-id 123 --template thanks

# 欢迎模板
python3 scripts/comment_manager.py reply --msg-id 1000000001 --comment-id 123 --template welcome

# 自定义模板
python3 scripts/comment_manager.py reply --msg-id 1000000001 --comment-id 123 --template custom --content "您的自定义内容"
```

**内置模板：**
- `thanks`: "感谢您的留言！您的支持是我们前进的动力💪"
- `welcome`: "欢迎关注！有任何问题随时留言交流😊"
- `custom`: 使用 --content 指定的内容

### 3. 删除评论

```bash
python3 scripts/comment_manager.py delete --msg-id <MSG_DATA_ID> --comment-id <COMMENT_ID>
```

### 4. 标记精选

```bash
python3 scripts/comment_manager.py elect --msg-id <MSG_DATA_ID> --comment-id <COMMENT_ID>
```

### 5. 取消精选

```bash
python3 scripts/comment_manager.py unelect --msg-id <MSG_DATA_ID> --comment-id <COMMENT_ID>
```

### 6. 打开/关闭评论

```bash
# 打开评论
python3 scripts/comment_manager.py open --msg-id <MSG_DATA_ID>

# 关闭评论
python3 scripts/comment_manager.py close --msg-id <MSG_DATA_ID>
```

## 如何获取 msg_data_id

msg_data_id 是文章群发时返回的唯一标识。有两种方式获取：

### 方法1：从群发接口返回值获取

使用 `wechat-publisher` skill 发布文章时，返回的 `msg_data_id` 就是所需的值。

### 方法2：从已发布文章列表获取

```bash
# 使用 wechat-backup skill 查看已发布文章
python3 .claude/skills/wechat-backup/scripts/backup.py --limit 1

# 从返回的 article_id 中提取 msg_data_id
```

**注意：** msg_data_id 和 article_id 不同，需要通过群发接口或文章详情获取。

## 环境配置

### 1. 安装依赖

```bash
cd .claude/skills/wechat-comment-manager
pip3 install -r requirements.txt
```

### 2. 配置 .env

```
WECHAT_APPID=wxXXXXXXXXXXXXXXXX
WECHAT_APPSECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

配置方法参考 `wechat-publisher` skill。

## 工作流程

1. **获取评论列表** - 查看文章的所有评论
2. **筛选评论** - 根据类型（普通/精选）筛选
3. **管理评论** - 回复、删除、标记精选
4. **批量操作** - 可以编写脚本批量处理评论

## 使用场景

### 场景1：日常评论管理

```bash
# 1. 查看最新评论
python3 scripts/comment_manager.py list --msg-id 1000000001

# 2. 回复用户
python3 scripts/comment_manager.py reply --msg-id 1000000001 --comment-id 123 --template thanks

# 3. 标记优质评论为精选
python3 scripts/comment_manager.py elect --msg-id 1000000001 --comment-id 123
```

### 场景2：批量回复

创建一个脚本批量回复评论：

```bash
#!/bin/bash
MSG_ID="1000000001"

# 获取评论列表，提取评论ID
# 然后批量回复
for comment_id in 123 124 125; do
    python3 scripts/comment_manager.py reply \
        --msg-id $MSG_ID \
        --comment-id $comment_id \
        --template thanks
done
```

### 场景3：删除不当评论

```bash
# 删除包含不当内容的评论
python3 scripts/comment_manager.py delete --msg-id 1000000001 --comment-id 999
```

## API 限制

根据微信公众号接口限制：
- **调用频率**：每天 10,000 次
- **每分钟**：1,050,000 次（基本不会达到）
- **评论数量**：每次最多获取 50 条评论

## 注意事项

- ⚠️ **msg_data_id 获取**：需要从群发接口返回值中获取
- ⚠️ **评论ID**：user_comment_id 从评论列表中获取
- ⚠️ **回复限制**：每条评论只能回复一次
- ⚠️ **精选数量**：每篇文章最多100条精选评论
- ✅ **模板回复**：使用内置模板可以快速回复

## 故障排除

### 1. 获取 token 失败
- 检查 AppID 和 AppSecret 是否正确
- 检查 IP 是否在白名单中

### 2. 找不到 msg_data_id
- 确认文章已经群发成功
- 从群发接口返回值中获取 msg_data_id

### 3. 回复失败
- 检查评论是否已经回复过（每条评论只能回复一次）
- 检查回复内容是否符合规范

### 4. 精选失败
- 检查精选评论数量是否已达上限（100条）
- 确认评论ID正确
