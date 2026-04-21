# 微信云托管 / 通用容器部署：FastAPI + Uvicorn
# 构建（在 SalesAssistant-Backend 目录下）：
#   docker build -t sales-assistant-api .
# 本地试运行：
#   docker run --rm -p 8080:80 -e OPENAI_API_KEY=xxx -e OPENAI_BASE_URL=https://api.siliconflow.cn/v1 sales-assistant-api

FROM python:3.9-slim

# 减少 Python 缓冲、便于日志实时输出
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    # 云托管若在控制台配置了其它监听端口，可在运行/发布时覆盖此变量
    PORT=80

WORKDIR /app

# 先复制依赖并安装，利用构建缓存
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 仅复制运行所需代码（具体排除见 .dockerignore）
COPY app ./app

EXPOSE 80

# 密钥与模型等请在云托管「环境变量」中配置，勿把 .env 打进镜像
# shell 形式以便读取 PORT
CMD sh -c 'exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-80}"'
