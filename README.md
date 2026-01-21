# 东华大学校园网自动登录脚本

这是一个用于东华大学校园网自动登录的 Python 脚本，可以帮助你快速连接校园网络。

## 功能特点

### 基础版本 (dhu.py)
- 🔐 自动获取会话ID并完成认证
- 🔄 自动处理重定向流程
- 📝 详细的调试信息输出
- 🔒 使用环境变量安全管理凭证
- ✅ 智能判断登录状态（避免重复登录）

### 守护进程版本 (daemon.py) ⭐️ 推荐
- 🔄 自动重连：每5分钟检测网络，断网自动重连
- ⏰ 定时重连：每天凌晨0:05自动重连（应对12点断线）
- 👥 多用户轮换：支持配置3个账号，自动轮换使用
- 🌐 智能检测：HTTP请求测试真实网络状态
- 🐳 Docker支持：一键部署，开机自启
- 🔁 容错机制：单个账号失败自动尝试下一个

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

**单个账号（基础版）：**
```
DHU_USERNAME=你的学号
DHU_PASSWORD=你的密码
```

**多个账号（守护进程版，推荐）：**
```
DHU_USER1_USERNAME=学号1
DHU_USER1_PASSWORD=密码1
DHU_USER2_USERNAME=学号2
DHU_USER2_PASSWORD=密码2
DHU_USER3_USERNAME=学号3
DHU_USER3_PASSWORD=密码3
```

**💡 为什么需要多个账号？**
- DHU校园网每个账号每月流量限制50GB
- 使用3个账号可以有效分担流量（总计150GB/月）
- 守护进程会自动轮换使用，无需手动切换

**⚠️ 注意：** `.env` 文件包含敏感信息，已被添加到 `.gitignore`，不会被提交到版本控制系统。

## 使用方法

### 方式一：单次登录（基础版）

运行脚本：
```bash
uv run python dhu.py
```

### 方式二：守护进程（推荐）

#### 本地运行
```bash
uv run python daemon.py
```

#### Docker运行（最推荐）⭐️

1. 配置多个账号到 `.env` 文件：
```bash
# 用户1（必填）
DHU_USER1_USERNAME=学号1
DHU_USER1_PASSWORD=密码1

# 用户2（可选，用于流量分担）
DHU_USER2_USERNAME=学号2
DHU_USER2_PASSWORD=密码2

# 用户3（可选，用于流量分担）
DHU_USER3_USERNAME=学号3
DHU_USER3_PASSWORD=密码3
```

2. 启动容器：
```bash
docker-compose up -d
```

3. 查看日志：
```bash
docker-compose logs -f
```

4. 停止服务：
```bash
docker-compose down
```

**Docker优势：**
- ✅ 容器自动重启（开机自启）
- ✅ 7x24小时稳定运行
- ✅ 隔离环境，不影响主系统
- ✅ 一键部署，方便管理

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

## 守护进程工作原理

```
启动 → 轮换选择用户 → 尝试登录 → 进入主循环
                                        ↓
                           ← ← ← ← ← ← ← ←
                           ↓
                    等待5分钟
                           ↓
                    检测网络状态
                           ↓
              ┌────────────┴────────────┐
              ↓                         ↓
          网络正常                  网络断开
              ↓                         ↓
        检查是否凌晨0:05          切换下一个用户
              ↓                         ↓
          是 → 重连              尝试重新登录
          否 → 继续等待
```

**双重触发机制：**
1. **网络检测触发**：每5分钟检测一次，访问 baidu.com 测试网络
2. **定时触发**：每天凌晨 0:05-0:10 强制重连（应对12点断线）

**智能轮换策略：**
- 每次重连自动切换到下一个账号
- 如果当前账号登录失败，自动尝试下一个
- 循环使用，自然分散流量

## 常见问题

### Q: 守护进程 vs 基础脚本，应该用哪个？
**A:**
- **基础脚本 (dhu.py)**：适合手动登录，临时使用
- **守护进程 (daemon.py)**：适合长期运行，自动重连，推荐使用
- **Docker部署**：最推荐，稳定可靠，开机自启

### Q: 提示"错误: 未找到任何用户配置"
**A:** 守护进程需要配置用户账号：
- 至少配置 `DHU_USER1_USERNAME` 和 `DHU_USER1_PASSWORD`
- 最多可配置3个用户（USER1、USER2、USER3）
- 变量名格式：`DHU_USER{N}_USERNAME` 和 `DHU_USER{N}_PASSWORD`

### Q: Docker容器启动后没反应？
**A:** 检查步骤：
1. 查看日志：`docker-compose logs -f`
2. 确认 `.env` 文件已创建且配置正确
3. 确认网络可以访问校园网认证页面

### Q: 提示"Login Failed"
**A:** 可能的原因：
- 用户名或密码错误
- 账号被冻结或异常
- 网络连接问题
- 校园网认证系统维护

### Q: 如何查看守护进程运行状态？
**A:**
- **Docker方式**：`docker-compose logs -f`
- **本地运行**：直接查看终端输出
- 日志会显示每次网络检测和登录尝试的结果

## 安全提示

- ✅ 不要将 `.env` 文件提交到 Git 仓库
- ✅ 不要在代码中硬编码账号密码
- ✅ 定期修改密码以保证账号安全
- ✅ 仅在可信任的设备上使用此脚本

## 文件说明

```
network/
├── dhu.py                 # 基础登录脚本（单次使用）
├── daemon.py              # 守护进程（自动重连）⭐️
├── Dockerfile             # Docker镜像配置
├── docker-compose.yml     # Docker编排文件
├── requirements.txt       # Python依赖
├── .env                   # 配置文件（需要自己创建）
├── .env.example           # 配置文件模板
├── .gitignore             # Git忽略文件配置
├── README.md              # 说明文档
├── pyproject.toml         # 项目配置
└── uv.lock                # 依赖锁定文件
```

## 许可证

本项目仅供学习交流使用，请遵守学校网络使用规定。

## 更新日志

### v2.0.0 (计划中)
- ✨ 新增守护进程模式（daemon.py）
- ✨ 支持多用户轮换（最多3个账号）
- ✨ 自动网络检测与重连（每5分钟）
- ✨ 定时重连机制（凌晨0:05）
- ✨ Docker支持（一键部署）
- ✨ 智能容错机制
- 📝 完善文档和使用说明

### v1.0.0
- ✨ 初始版本
- ✨ 支持自动登录
- ✨ 使用环境变量管理凭证
- ✨ 添加详细的调试信息

---

如有问题或建议，欢迎提出 Issue 或 Pull Request。
