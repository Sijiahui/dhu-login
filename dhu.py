from urllib import parse
import requests
import os
from dotenv import load_dotenv

# 加载.env文件
load_dotenv()

REDIRECT_URL = 'http://baidu.com/?cmd=redirect&arubalp=12345'
POST_URL = 'https://portalwy.dhu.edu.cn/post.php'
USERNAME = os.getenv('DHU_USERNAME')
PASSWORD = os.getenv('DHU_PASSWORD')


def getSESSID():
    global POST_URL
    original_post_url = POST_URL  # 保存原始URL
    try:
        resp = requests.session().get(REDIRECT_URL, allow_redirects=True, timeout=10)
        # set PHPSESSID in /switch.php
        if not resp.history:
            print("Already logged in!")
            return {"status": 0, "cookie": None}
        else:
            # 调试信息：打印重定向历史
            print(f"重定向历史长度: {len(resp.history)}")
            for i, hist_resp in enumerate(resp.history):
                print(f"  [{i}] {hist_resp.status_code} -> {hist_resp.url}")
            print(f"最终URL: {resp.url}")

            # 检查是否有足够的历史记录
            if len(resp.history) < 3:
                print(f"警告: 重定向历史只有 {len(resp.history)} 个，尝试使用最后一个历史记录")
                if len(resp.history) > 0:
                    target_index = len(resp.history) - 1
                else:
                    print("错误: 没有重定向历史记录")
                    return {"status": 0, "cookie": None}
            else:
                target_index = 2

            print(f"使用历史记录索引: {target_index}")
            print(f"Cookies: {resp.history[target_index].cookies}")
            param = parse.urlparse(resp.history[target_index].url)
            # 验证域名是否为有效的校园网域名
            if param.netloc and 'dhu.edu.cn' in param.netloc:
                POST_URL = POST_URL.replace("portalwy.dhu.edu.cn", param.netloc)
                print(f"更新POST_URL为: {POST_URL}")
            else:
                print(f"警告: 重定向域名 {param.netloc} 不是有效的校园网域名，保持原始POST_URL: {original_post_url}")
                POST_URL = original_post_url  # 恢复原始URL

            return {"status": 1, "cookie": resp.history[target_index].cookies}
    except Exception as e:
        print(f"获取会话ID失败: {e}")
        POST_URL = original_post_url  # 出错时恢复原始URL
        return {"status": 0, "cookie": None}


def login():
    # 检查环境变量是否设置
    if not USERNAME or not PASSWORD:
        print("错误: 请在.env文件中设置DHU_USERNAME和DHU_PASSWORD")
        return

    sessid_resp = getSESSID()
    if sessid_resp.get("status") == 1:
        cookies = sessid_resp.get("cookie")
        print(cookies)
        print(POST_URL)
        resp = requests.session().post(POST_URL, cookies=cookies, data={"username": USERNAME, "password": PASSWORD})
        # 检查是否有重定向历史
        if resp.history and len(resp.history) > 0:
            # 检查最后一个重定向URL是否包含错误
            last_redirect = resp.history[-1]
            if "error" in last_redirect.url:
                param = parse.urlparse(last_redirect.url)
                qs = parse.parse_qs(param.query)
                error_msg = qs.get('error', ['未知错误'])[0]
                print(f"Login Failed!,Error:{error_msg}")
            else:
                print("Login Succeed!")
        else:
            # 没有重定向，检查最终响应
            if "error" in resp.url:
                param = parse.urlparse(resp.url)
                qs = parse.parse_qs(param.query)
                error_msg = qs.get('error', ['未知错误'])[0]
                print(f"Login Failed!,Error:{error_msg}")
            else:
                print("Login Succeed!")
    elif sessid_resp.get("status") == 0:
        print("Skipped login...")


if __name__ == '__main__':
    login()