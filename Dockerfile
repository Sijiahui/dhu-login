FROM python:3.9-slim

WORKDIR /app

# 设置时区为北京时间
ENV TZ=Asia/Shanghai
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# 安装系统工具和 Python 依赖
RUN apt-get update && \
    apt-get install -y --no-install-recommends iputils-ping && \
    rm -rf /var/lib/apt/lists/* && \
    pip install --no-cache-dir requests python-dotenv

# 复制主程序
COPY daemon.py .

# 使用 -u 参数确保输出不被缓冲
CMD ["python", "-u", "daemon.py"]
