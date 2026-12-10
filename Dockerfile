
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Python 和模型运行环境
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    MPLBACKEND=Agg \
    HF_HOME=/app/.cache/huggingface \
    SENTENCE_TRANSFORMERS_HOME=/app/.cache/sentence-transformers

# 安装 Python 依赖
COPY requirements.txt .
COPY constraints.txt .

# 升级 pip
RUN python -m pip install --no-cache-dir --upgrade pip

# 安装 CPU 版 PyTorch，避免引入 CUDA 依赖
RUN python -m pip install --no-cache-dir \
    torch==2.14.1 \
    --index-url https://download.pytorch.org/whl/cpu

# 安装项目依赖，并通过 constraints.txt 固定 CPU 版 PyTorch
RUN python -m pip install --no-cache-dir \
    --default-timeout=300 \
    --retries=5 \
    -c constraints.txt \
    -r requirements.txt

# 复制项目文件
COPY src/ ./src/
COPY data/ ./data/
COPY README.md .

# 创建运行目录
RUN mkdir -p /app/reports /app/.cache/huggingface /app/.cache/sentence-transformers

# 启动 Agent
CMD ["python", "-m", "src.agent"]
