# 微信公众号发布配置指南

## 第一步：获取 AppID 和 AppSecret

1. 登录微信公众平台
   - 访问：https://mp.weixin.qq.com
   - 使用管理员账号登录

2. 进入基本配置
   - 左侧菜单：设置与开发 → 基本配置
   - 或直接访问：https://mp.weixin.qq.com/advanced/advanced?action=dev&t=advanced/dev&token=YOUR_TOKEN&lang=zh_CN

3. 查看 AppID
   - 开发者ID(AppID)：直接显示，复制即可

4. 生成 AppSecret
   - 点击"重置"按钮
   - 使用管理员微信扫码确认
   - 生成后立即复制保存（只显示一次）

## 第二步：配置 IP 白名单

1. 在基本配置页面找到"IP白名单"
2. 点击"修改"
3. 添加你的 IP 地址：
   - 本地开发：查询本地公网 IP（访问 https://ip.cn）
   - 服务器部署：添加服务器公网 IP
4. 保存配置

## 第三步：配置 .env 文件

在 `.claude/skills/wechat-publisher/` 目录创建 `.env` 文件：

```bash
WECHAT_APPID=wxXXXXXXXXXXXXXXXX
WECHAT_APPSECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

## 测试配置

运行测试命令：

```bash
cd .claude/skills/wechat-publisher
python3 scripts/publish.py --test
```

如果配置正确，会显示：
```
✓ access_token 获取成功
✓ 配置测试通过
```

## 常见问题

### 1. 获取 token 失败

**错误信息**：`{"errcode":40164,"errmsg":"invalid ip xxx.xxx.xxx.xxx"}`

**解决方法**：IP 未加入白名单，请在公众号后台添加

### 2. 上传图片失败

**错误信息**：`{"errcode":40007,"errmsg":"invalid media_id"}`

**解决方法**：
- 检查图片格式（支持 jpg/png）
- 检查图片大小（不超过 2MB）

### 3. 创建草稿失败

**错误信息**：`{"errcode":45009,"errmsg":"reach max api daily quota limit"}`

**解决方法**：API 调用次数超限，等待第二天重置

## 安全提示

- ⚠️ AppSecret 是敏感信息，不要提交到 Git
- ⚠️ .env 文件已在 .gitignore 中
- ⚠️ 定期更换 AppSecret
- ⚠️ 不要在公开场合泄露配置信息
