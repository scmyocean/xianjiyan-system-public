#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 2 || $# -gt 3 ]]; then
  echo "用法：$0 <私有仓库路径> <公开仓库路径> [--dry-run]"
  exit 1
fi

SRC="$1"
DST="$2"
MODE="${3:-}"

if [[ ! -d "$SRC" ]]; then
  echo "错误：私有仓库路径不存在：$SRC"
  exit 1
fi

mkdir -p "$DST"

ARGS=(
  -av
  --delete
  --exclude=".git"
  --exclude=".DS_Store"
  --exclude=".opencode"
  --exclude=".bun"
  --exclude="node_modules"
  --exclude="**/node_modules"
  --exclude="个人素材库"
  --exclude="知识库"
  --exclude="草稿文章"
  --exclude="已发布"
  --exclude="归档文件"
  --exclude="图片资源"
  --exclude="_协作文档"
  --exclude="写作参考/爆款公众号文章参考"
  --exclude="写作参考/先机哥个人简介.md"
  --exclude=".claude/settings.local.json"
  --exclude=".claude/skills/**/.env"
  --exclude=".claude/skills/**/.token_cache"
  --exclude="**/__pycache__"
  --exclude="*.log"
)

if [[ "$MODE" == "--dry-run" ]]; then
  ARGS+=(--dry-run)
fi

rsync "${ARGS[@]}" "$SRC/" "$DST/"

echo "同步完成：$SRC -> $DST"
