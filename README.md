# 云影AI公众号写作系统（公开版）

这是一个可复刻的公开模板仓库，目标是提供完整工作流与脚本能力，同时不包含任何私人素材、客户数据、已发布内容与密钥配置。

## 这个公开版包含什么

- 系统规则与模板：`系统配置/`
- 写作与协作规范：`AGENTS.md`
- 工作流技能脚本：`.claude/skills/`
- 说明文档：`README.md`

## 这个公开版不包含什么

- 私人素材与业务数据：`个人素材库/`、`知识库/`
- 生产内容与归档：`草稿文章/`、`已发布/`、`归档文件/`
- 本地缓存与会话：`.opencode/`、`.bun/`
- 本机配置与密钥：`.env`、`.token_cache`、`.claude/settings.local.json`

## 标准写作流程（10步）

1. 需求分析
2. 主题确定
3. 素材研究
4. 标题创作
5. 文章正文
6. 初稿审校
7. 风格优化
8. 去AI味
9. 配图规划
10. 完整交付

详细规则请看：`AGENTS.md` 与 `系统配置/`。

## 快捷指令

```bash
/publish 草稿文章/项目文件夹
/review 文章正文.md
/moments
```

## 首次使用

1. 复制本仓库。
2. 按需创建你自己的私有目录：`个人素材库/`、`知识库/`、`草稿文章/` 等。
3. 在本地配置你自己的 `.env`（例如图片生成与微信发布相关配置）。
4. 按 `AGENTS.md` 与 `系统配置/` 开始写作与发布。

## 私有版到公开版同步建议

建议采用“白名单同步＋人工复核”方式，避免误传隐私：

```bash
rsync -av \
  --exclude=".git" \
  --exclude=".DS_Store" \
  --exclude=".opencode" \
  --exclude=".bun" \
  --exclude="个人素材库" \
  --exclude="知识库" \
  --exclude="草稿文章" \
  --exclude="已发布" \
  --exclude="归档文件" \
  --exclude="图片资源" \
  --exclude="_协作文档" \
  --exclude=".claude/settings.local.json" \
  --exclude=".claude/skills/**/.env" \
  --exclude=".claude/skills/**/.token_cache" \
  私有仓库路径/ 公开仓库路径/
```

同步后请务必执行：

```bash
git status --short
git grep -nE "access_token|appsecret|AppSecret|AKIA|sk-|ghp_" || true
```
