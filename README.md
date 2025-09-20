# ncmp

ncmp (NetEase Cloud Music Partner/网易云音乐合伙人)

基于 Python 的网易云音乐「音乐合伙人」任务脚本，支持本地运行与 GitHub Actions 定时执行。

## 功能特点

- 全自动完成音乐合伙人日常任务
  - 完成每日 5 个基础任务
  - 完成每日 7 个额外评分任务（可选）
- 自动评论能力
  - 评分同时自动生成中文短评（长度≥3，默认≥4），可配置开关与最小长度
- 便捷的部署方式
  - 支持本地手动运行
  - 支持 GitHub Actions 自动执行
- 完善的通知机制
  - Cookie 失效自动发送邮件提醒
- 一次配置持续使用
  - 支持自动登录账号并刷新 Cookie，基于 pyncm（https://github.com/mos9527/pyncm）

## 使用前准备

如果你从未接触过 GitHub Actions 与 Cookie 相关操作，可先阅读：ncmp 使用指北（https://blog.nyaashino.com/post/ncmp_quickstart）。

### 获取网易云音乐 Cookie

1. 登录 https://music.163.com/
2. 打开开发者工具（F12）
3. 切换到 Network（网络）
4. 刷新页面，在请求头里找到 `cookie` 中的 `MUSIC_U` 与 `__csrf`

### Cookie 自动刷新配置（可选）

需要一个具有最小必要权限的 GitHub Personal Access Token（PAT），用于在 Actions 中安全地刷新 Cookie。

简要步骤：
- 进入 https://github.com/settings/tokens 生成 token（Fine-grained 或 classic 均可）
- 选择仅对本仓库生效，授予管理 secrets 所需的最小权限
- 将生成的 Token 保存为仓库 Secrets：`GH_TOKEN`

并添加以下 Secrets：
- `NETEASE_PHONE`：你的网易云音乐手机号
- `NETEASE_PASSWORD` 或 `NETEASE_MD5_PASSWORD`（强烈推荐 MD5）

启用工作流：确保 `.github/workflows/refresh_cookie.yml` 已启用，可在 Actions 页面手动试跑。

### 配置邮箱通知（可选）

支持任意提供 SMTP 的邮箱服务。示例（Gmail）：

```json
{
  "notify_email": "your.email@gmail.com",
  "email_password": "YOUR_APP_SPECIFIC_PASSWORD",
  "smtp_server": "smtp.gmail.com",
  "smtp_port": 465
}
```

QQ 邮箱需在设置里开启 SMTP 并获取授权码。

## 使用方法

### 方式一：本地手动执行

1. 克隆仓库

```bash
git clone https://github.com/ACAne0320/ncmp.git
cd ncmp
```

2. 安装依赖

```bash
pip install -r requirements.txt
```

3. 复制并编辑配置文件

```bash
cp config/setting.example.json config/setting.json
```

4. 编辑 `config/setting.json`，填写以下配置（示例）

```json
{
  "Cookie_MUSIC_U": "YOUR_MUSIC_U_COOKIE",
  "Cookie___csrf": "YOUR_CSRF_TOKEN",
  "notify_email": "your.email@gmail.com",
  "email_password": "YOUR_APP_SPECIFIC_PASSWORD",
  "smtp_server": "smtp.gmail.com",
  "smtp_port": 465,
  "wait_time_min": 15,
  "wait_time_max": 20,
  "full_extra_tasks": false,  // 完成所有额外任务（true/false）
  "score": 3,                 // 评分策略：1=1-2分，2=2-3分，3=3-4分（默认），4=固定4分
  "enable_auto_comment": true, // 自动评论开关（true/false）
  "comment_min_length": 4      // 评论最小长度（≥3，默认4）
}
```

5. 运行测试脚本确认配置

```bash
python tests/test_auto_score.py
```

6. 运行主程序

```bash
python main.py
```

### 方式二：GitHub Actions 自动执行

1. Fork 本仓库到你的 GitHub 账号

2. 配置 GitHub Secrets（Settings → Secrets and variables → Actions）

- `MUSIC_U`：网易云音乐 MUSIC_U Cookie
- `CSRF`：网易云音乐 CSRF Token
- `NOTIFY_EMAIL`：邮箱地址（可选）
- `EMAIL_PASSWORD`：邮箱密码/授权码（可选）
- `SMTP_SERVER`：可选（如 `smtp.gmail.com`）
- `SMTP_PORT`：可选（如 `465`）
- `WAIT_TIME_MIN`：最小等待时间（默认 15）
- `WAIT_TIME_MAX`：最大等待时间（默认 20）
- `FULL_EXTRA_TASKS`：是否完成所有额外任务（默认 false）
- `SCORE`：评分策略（默认 3）
- `ENABLE_AUTO_COMMENT`：自动评论开关（true/false，默认 true）
- `COMMENT_MIN_LENGTH`：评论最小长度（可选，默认 4；平台要求≥3）

3. 启用 Actions
- 进入仓库的 Actions 页面
- 点击启用工作流
- 将按预设 CRON 定时执行（默认北京时间 1:00）

## 注意事项

- 邮箱密码为授权码（非邮箱登录密码）
- 任务提交通常增加 15~20 秒随机等待，降低频率风控
- 建议使用 GitHub Actions 定时任务，避免遗漏每日任务
- 网易云音乐的 Cookie 通常两周左右过期，建议开启失效通知
- Cookie 自动刷新使用 pyncm 登录；如使用明文，将在本地进行 MD5 加密

## 自动评论配置说明

- 功能概述
  - 在评分同时自动附带一条中文短评，默认使用内置模板随机生成
  - 默认最小长度 4（平台要求≥3），可通过配置/Secrets 调整
  - 每日评论积分由平台限制；超限时仍会随评分提交但可能不再计入评论分

- GitHub Actions Secrets（推荐）
  - `ENABLE_AUTO_COMMENT`: `true`/`false`
  - `COMMENT_MIN_LENGTH`: 整数（默认 4）

- 配置文件（可选）

```json
{
  "enable_auto_comment": true,
  "comment_min_length": 4,
  "comment_templates": ["旋律不错","节奏顺滑","氛围很棒"]
}
```

- 运行日志
  - 当附带评论时，日志会输出：`已附带评论（N字）: <文本>`

## 自检脚本：评论生成快速校验

用于本地模拟生成多条评论并校验长度与字符合法性：

```bash
python tests/test_comment_generator.py
```

- 校验内容
  - 生成 20 条评论，长度 ≥ 最小长度（默认 4，可通过 `COMMENT_MIN_LENGTH` 覆盖）
  - 过滤控制字符（如换行），确保内容为可读中文短评
  - 控制台打印样例方便人工快速查看

## 声明

- 本项目仅供学习交流使用
- 不得用于商业用途
- 使用本脚本产生的一切后果由使用者自行承担

## 致谢

- qinglong-sign（https://github.com/KotoriMinami/qinglong-sign）
- CloudMusicBot（https://github.com/C20C01/CloudMusicBot）
- NeteaseCloudMusicApi（https://github.com/Binaryify/NeteaseCloudMusicApi）
- pyncm（https://github.com/mos9527/pyncm）

## 反馈

如有问题或建议，欢迎在 Issues（https://github.com/ACAne0320/ncmp/issues）反馈，或联系：

- 邮箱：nyaashino@gmail.com

如果这个项目对你有帮助，欢迎 Star 支持。

