# 东华大学校园网自动登录脚本

这是一个用于东华大学校园网自动登录的 Python 脚本，可以帮助你快速连接校园网络。

## 功能特点

- 🔐 自动获取会话ID并完成认证
- 🔄 自动处理重定向流程
- 📝 详细的调试信息输出
- 🔒 使用环境变量安全管理凭证
- ✅ 智能判断登录状态（避免重复登录）

## 环境要求

- Python 3.6+
- requests 库
- python-dotenv 库

## 安装步骤

### 1. 克隆或下载项目

```bash
git clone
```

### 2. 安装依赖

使用 pip 安装：
```bash
pip install requests python-dotenv
```

或使用 uv（推荐）：
```bash
uv sync
```

### 3. 配置账号信息

复制 `.env.example` 文件为 `.env`：
```bash
cp .env.example .env
```

编辑 `.env` 文件，填写你的账号信息：
```
DHU_USERNAME=你的学号
DHU_PASSWORD=你的密码
```

**⚠️ 注意：** `.env` 文件包含敏感信息，已被添加到 `.gitignore`，不会被提交到版本控制系统。

## 使用方法

运行脚本：
```bash
python dhu.py
```

### 运行结果说明

**成功登录：**
```
重定向历史长度: 3
  [0] 302 -> http://baidu.com/...
  [1] 302 -> https://portalwy.dhu.edu.cn/...
  [2] 302 -> https://portalwy.dhu.edu.cn/...
最终URL: ...
使用历史记录索引: 2
Cookies: <RequestsCookieJar...>
Login Succeed!
```

**已登录状态：**
```
Already logged in!
Skipped login...
```

**登录失败：**
```
Login Failed!, Error: 用户名或密码错误
```

**环境变量未设置：**
```
错误: 请在.env文件中设置DHU_USERNAME和DHU_PASSWORD
```

## 工作原理

1. **获取会话ID (`getSESSID`)**
   - 访问重定向URL触发认证流程
   - 从重定向历史中提取 PHPSESSID cookie
   - 动态处理不同长度的重定向链

2. **登录认证 (`login`)**
   - 检查环境变量是否正确设置
   - 使用获取的 session cookie 发送 POST 请求
   - 解析响应判断登录是否成功

## 常见问题

### Q: 提示"错误: 请在.env文件中设置DHU_USERNAME和DHU_PASSWORD"
**A:** 请检查：
- 是否已创建 `.env` 文件（不是 `.env.example`）
- `.env` 文件中是否正确填写了账号密码
- 变量名是否为 `DHU_USERNAME` 和 `DHU_PASSWORD`

### Q: 提示"Login Failed"
**A:** 可能的原因：
- 用户名或密码错误
- 账号被冻结或异常
- 网络连接问题
- 校园网认证系统维护

### Q: 一直显示"Already logged in!"
**A:** 说明当前网络已经处于登录状态，无需重复登录。

## 安全提示

- ✅ 不要将 `.env` 文件提交到 Git 仓库
- ✅ 不要在代码中硬编码账号密码
- ✅ 定期修改密码以保证账号安全
- ✅ 仅在可信任的设备上使用此脚本

## 文件说明

```
network/
├── dhu.py              # 主程序文件
├── .env                # 配置文件（需要自己创建）
├── .env.example        # 配置文件模板
├── .gitignore          # Git忽略文件配置
├── README.md           # 说明文档
└── uv.lock             # 依赖锁定文件
```

## 许可证

本项目仅供学习交流使用，请遵守学校网络使用规定。

## 更新日志

### v1.0.0
- ✨ 初始版本
- ✨ 支持自动登录
- ✨ 使用环境变量管理凭证
- ✨ 添加详细的调试信息

---

如有问题或建议，欢迎提出 Issue 或 Pull Request。
