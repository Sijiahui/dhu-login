# 东华大学校园网自动登录

一个面向东华大学校园网认证环境的 Python 登录脚本，提供单次登录和守护进程两种运行方式。守护进程支持定时检测网络、断线重登和最多 3 个账号轮换，也可以通过 Docker 长期运行。

> 本项目需要在能够访问东华大学校园网认证门户的网络环境中运行。请遵守学校网络管理规定，并妥善保管账号凭据。

## 功能

- 单次登录：检测当前网络状态并完成校园网认证
- 自动重连：守护进程每 5 分钟检测一次网络，异常时尝试重新登录
- 多账号轮换：支持配置 1 至 3 个账号，登录失败时自动尝试其他账号
- 定时检查：每天 00:05 至 00:10 时间窗口内触发一次登录检查
- 动态门户地址：从认证重定向链中识别 `dhu.edu.cn` 门户域名
- Docker 部署：支持容器自动重启、主机网络和北京时间

## 项目结构

```text
.
├── dhu.py                 # 单次登录脚本
├── daemon.py              # 自动检测和重连守护进程
├── .env.example           # 守护进程配置示例
├── pyproject.toml         # Python 项目与依赖配置
├── uv.lock                # uv 依赖锁文件
├── Dockerfile             # 容器镜像配置
├── docker-compose.yml     # Docker Compose 配置
└── README.md
```

## 环境要求

- Python 3.8 或更高版本
- 能够访问东华大学校园网认证门户
- 守护进程需要系统提供 `ping` 命令
- 可选：[`uv`](https://docs.astral.sh/uv/) 或 Docker Compose

Python 依赖包括：

- `requests >= 2.31.0`
- `python-dotenv >= 1.0.0`

## 快速开始

### 1. 克隆项目

```bash
git clone https://gitee.com/iai-dh/dhu-login.git
cd dhu-login
```

### 2. 安装依赖

推荐使用 uv：

```bash
uv sync
```

也可以使用 pip：

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install requests python-dotenv
```

Windows PowerShell 激活虚拟环境时使用：

```powershell
.venv\Scripts\Activate.ps1
```

## 单次登录

复制配置模板，并在 `.env` 中添加单账号配置：

```bash
cp .env.example .env
```

```dotenv
DHU_USERNAME=你的学号
DHU_PASSWORD=你的密码
```

运行：

```bash
uv run python dhu.py
```

未使用 uv 时运行：

```bash
python dhu.py
```

如果检测到网络已经完成认证，脚本会跳过登录。

## 守护进程

守护进程使用编号账号变量。至少配置第 1 个账号，其余账号可选：

```bash
cp .env.example .env
```

```dotenv
DHU_USER1_USERNAME=学号1
DHU_USER1_PASSWORD=密码1

DHU_USER2_USERNAME=学号2
DHU_USER2_PASSWORD=密码2

DHU_USER3_USERNAME=学号3
DHU_USER3_PASSWORD=密码3
```

本地运行：

```bash
uv run python daemon.py
```

守护进程启动后会立即执行一次登录检查，之后每 300 秒通过 `ping baidu.com` 判断公网连通性。网络异常时，它会依次尝试已配置账号；按 `Ctrl+C` 可停止进程。

## Docker 部署

先按上一节创建并填写 `.env`，然后执行：

```bash
docker compose up -d --build
```

查看日志：

```bash
docker compose logs -f
```

查看状态：

```bash
docker compose ps
```

停止并移除容器：

```bash
docker compose down
```

Compose 配置使用 `network_mode: host`，最适合直接部署在 Linux 主机上。Docker Desktop 对 host 网络的支持取决于版本和本地设置；如果容器无法访问认证门户，建议先使用本地 Python 方式运行，或确认 Docker Desktop 已启用 host networking。

## 工作流程

```text
启动
  |
  v
加载账号 -> 获取校园网重定向和会话 Cookie -> 提交账号密码
  |                                           |
  |                                           v
  |                                    登录失败则轮换账号
  v
每 5 分钟检测网络
  |
  +-- 网络正常 -> 继续等待
  |
  +-- 网络异常 -> 轮换账号并重新登录
```

认证时，脚本会访问用于触发门户重定向的 URL，从重定向历史中取得会话 Cookie，并且仅接受域名中包含 `dhu.edu.cn` 的认证门户地址。

## 常见问题

### 提示未找到用户配置

`daemon.py` 至少需要以下两个变量：

```dotenv
DHU_USER1_USERNAME=你的学号
DHU_USER1_PASSWORD=你的密码
```

注意：`dhu.py` 使用 `DHU_USERNAME` 和 `DHU_PASSWORD`，与守护进程的变量名不同。

### 一直显示网络异常

守护进程依赖 `ping baidu.com`：

1. 确认系统安装了 `ping`；Docker 镜像已安装 `iputils-ping`。
2. 确认 DNS 能够解析 `baidu.com`。
3. 确认主机或网络没有禁用 ICMP。
4. 直接运行 `ping -c 1 baidu.com` 检查返回结果。

### Docker 容器无法认证

1. 使用 `docker compose logs -f` 查看具体错误。
2. 确认 `.env` 与 `docker-compose.yml` 位于同一目录。
3. 确认宿主机本身处于校园网环境并能访问认证门户。
4. 确认当前 Docker 环境支持 Compose 文件中的 host 网络模式。

### 登录失败

常见原因包括账号或密码错误、账号状态异常、认证门户暂时不可用，以及当前网络并非东华大学校园网。脚本日志会输出门户返回的错误信息。

## 安全说明

- 不要提交 `.env`；该文件已加入 `.gitignore`。
- 不要在源码、日志或问题反馈中公开账号密码。
- 建议仅在自己管理且可信的设备上运行。
- 多账号功能用于故障切换和轮换登录，请确保所有账号均由你合法使用。

## 开发检查

项目当前没有自动化测试。修改 Python 代码后，可先进行语法检查：

```bash
uv run python -m py_compile dhu.py daemon.py
```
