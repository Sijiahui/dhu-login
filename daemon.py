#!/usr/bin/env python3
"""
DHU校园网自动登录守护进程
集成功能：多用户轮换、自动重连、网络检测、定时重连
"""

from urllib import parse
import requests
import os
import time
import platform
from datetime import datetime
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置
REDIRECT_URL = 'http://baidu.com/?cmd=redirect&arubalp=12345'
POST_URL = 'https://portalwy.dhu.edu.cn/post.php'
NETWORK_CHECK_URL = 'https://www.baidu.com'
CHECK_INTERVAL = 300  # 5分钟检测一次
MIDNIGHT_HOUR = 0  # 凌晨0点后重连
MIDNIGHT_MINUTE_START = 5  # 0:05开始
MIDNIGHT_MINUTE_END = 10  # 0:10结束

# 加载多用户配置
USERS = []
for i in range(1, 4):  # 支持3个用户
    username = os.getenv(f'DHU_USER{i}_USERNAME')
    password = os.getenv(f'DHU_USER{i}_PASSWORD')
    if username and password:
        USERS.append({'username': username, 'password': password, 'index': i})

if not USERS:
    print("错误: 未找到任何用户配置，请在.env文件中至少配置一个用户")
    exit(1)

# 当前用户索引
current_user_index = 0


def log(message):
    """统一日志输出"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[{timestamp}] {message}")


def get_next_user():
    """获取下一个用户（轮换策略）"""
    global current_user_index
    current_user_index = (current_user_index + 1) % len(USERS)
    return USERS[current_user_index]


def check_network():
    """检测网络连接状态（通过ping命令）"""
    try:
        # Windows 使用 -n，Linux/macOS 使用 -c
        param = "-n 1" if platform.system().lower() == "windows" else "-c 1"
        # Ping baidu.com 判断网络状态
        status = os.system(f"ping {param} baidu.com > /dev/null 2>&1")
        return status == 0
    except Exception as e:
        log(f"网络检测失败: {e}")
        return False


def is_midnight_time():
    """检查是否在凌晨重连时间段（0:05-0:10）"""
    now = datetime.now()
    return (now.hour == MIDNIGHT_HOUR and
            MIDNIGHT_MINUTE_START <= now.minute <= MIDNIGHT_MINUTE_END)


def getSESSID():
    """获取会话ID"""
    global POST_URL
    original_post_url = POST_URL  # 保存原始URL
    try:
        resp = requests.session().get(REDIRECT_URL, allow_redirects=True, timeout=10)

        if not resp.history:
            log("已经处于登录状态")
            return {"status": 0, "cookie": None}

        # 处理重定向历史
        if len(resp.history) < 3:
            if len(resp.history) > 0:
                target_index = len(resp.history) - 1
            else:
                log("错误: 没有重定向历史记录")
                return {"status": 0, "cookie": None}
        else:
            target_index = 2

        param = parse.urlparse(resp.history[target_index].url)
        # 验证域名是否为有效的校园网域名
        if param.netloc and 'dhu.edu.cn' in param.netloc:
            POST_URL = POST_URL.replace("portalwy.dhu.edu.cn", param.netloc)
            log(f"更新POST_URL为: {POST_URL}")
        else:
            log(f"警告: 重定向域名 {param.netloc} 不是有效的校园网域名，保持原始POST_URL: {original_post_url}")
            POST_URL = original_post_url  # 恢复原始URL

        return {"status": 1, "cookie": resp.history[target_index].cookies}

    except Exception as e:
        log(f"获取会话ID失败: {e}")
        POST_URL = original_post_url  # 出错时恢复原始URL
        return {"status": 0, "cookie": None}


def login_with_user(username, password):
    """使用指定用户登录"""
    log(f"尝试使用用户 {username} 登录...")

    sessid_resp = getSESSID()
    if sessid_resp.get("status") == 0:
        return False

    try:
        cookies = sessid_resp.get("cookie")
        resp = requests.session().post(
            POST_URL,
            cookies=cookies,
            data={"username": username, "password": password},
            timeout=10
        )

        # 检查登录结果
        if resp.history and len(resp.history) > 0:
            last_redirect = resp.history[-1]
            if "error" in last_redirect.url:
                param = parse.urlparse(last_redirect.url)
                qs = parse.parse_qs(param.query)
                error_msg = qs.get('error', ['未知错误'])[0]
                log(f"登录失败: {error_msg}")
                return False
            else:
                log(f"✓ 登录成功! 用户: {username}")
                return True
        else:
            if "error" in resp.url:
                param = parse.urlparse(resp.url)
                qs = parse.parse_qs(param.query)
                error_msg = qs.get('error', ['未知错误'])[0]
                log(f"登录失败: {error_msg}")
                return False
            else:
                log(f"✓ 登录成功! 用户: {username}")
                return True

    except Exception as e:
        log(f"登录过程出错: {e}")
        return False


def try_login_with_rotation():
    """尝试登录（失败时自动轮换用户）"""
    attempts = 0
    max_attempts = len(USERS)

    while attempts < max_attempts:
        user = get_next_user()
        if login_with_user(user['username'], user['password']):
            return True
        attempts += 1
        log(f"尝试下一个用户... ({attempts}/{max_attempts})")
        time.sleep(2)  # 短暂延迟后尝试下一个

    log("警告: 所有用户登录均失败，将在下次检测时重试")
    return False


def main():
    """主守护进程"""
    log("=" * 60)
    log("DHU校园网自动登录守护进程启动")
    log(f"已加载 {len(USERS)} 个用户配置")
    log(f"检测间隔: {CHECK_INTERVAL}秒 ({CHECK_INTERVAL//60}分钟)")
    log(f"定时重连: 每天 {MIDNIGHT_HOUR:02d}:{MIDNIGHT_MINUTE_START:02d}-{MIDNIGHT_HOUR:02d}:{MIDNIGHT_MINUTE_END:02d}")
    log("=" * 60)

    # 首次登录尝试
    log("\n>>> 执行首次登录")
    try_login_with_rotation()

    last_midnight_reconnect_date = datetime.now().date()

    # 主循环
    while True:
        try:
            time.sleep(CHECK_INTERVAL)

            log("\n>>> 执行定期检测")

            # 检查是否需要凌晨重连
            current_date = datetime.now().date()
            if is_midnight_time() and current_date != last_midnight_reconnect_date:
                log("触发定时重连（凌晨0:05）")
                if try_login_with_rotation():
                    last_midnight_reconnect_date = current_date
                continue

            # 检查网络状态
            if check_network():
                log("✓ 网络正常")
            else:
                log("✗ 网络异常，尝试重新登录")
                try_login_with_rotation()

        except KeyboardInterrupt:
            log("\n收到停止信号，退出守护进程")
            break
        except Exception as e:
            log(f"主循环出错: {e}")
            log("等待下次检测...")


if __name__ == '__main__':
    main()
