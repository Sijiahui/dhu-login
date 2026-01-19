FROM python:3.11-slim

WORKDIR /app

# 复制依赖文件
COPY requirements.txt .

# 安装依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制主程序
COPY daemon.py .

# 使用 -u 参数确保输出不被缓冲
CMD ["python", "-u", "daemon.py"]
