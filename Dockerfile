FROM registry.cn-hangzhou.aliyuncs.com/library/python:3.11-slim

WORKDIR /app

# 设置时区为北京时间
ENV TZ=Asia/Shanghai
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# 安装依赖
RUN pip install --no-cache-dir requests python-dotenv

# 复制主程序
COPY daemon.py .

# 使用 -u 参数确保输出不被缓冲
CMD ["python", "-u", "daemon.py"]
