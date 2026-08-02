# syntax=docker/dockerfile:1
ARG PYTHON_VERSION=3.12

# ----------------------------------------------------------------------------
# Stage 1: builder —— 仅安装依赖，产物是一个干净、不含安装工具链的 venv
# ----------------------------------------------------------------------------
FROM python:${PYTHON_VERSION}-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /build

# 先单独复制并安装依赖，最大化利用层缓存（改代码不会重装依赖）
COPY requirements.txt .
RUN python -m venv /opt/venv \
 && /opt/venv/bin/pip install --no-cache-dir --upgrade pip \
 && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt \
 # 运行时用不到安装工具链，剥离 pip
 # （Python 3.12 的 venv 默认已不含 setuptools / wheel）
 && /opt/venv/bin/pip uninstall -y pip \
 && find /opt/venv -depth -type d -name "__pycache__" -exec rm -rf {} +

# ----------------------------------------------------------------------------
# Stage 2: runtime —— 最终镜像：只有运行时所需依赖，无 pip / setuptools
# ----------------------------------------------------------------------------
FROM python:${PYTHON_VERSION}-slim AS runtime

LABEL maintainer="matiastang" \
      description="MT_BINGWALLPAPER" \
      version="0.0.5"

# 时区：保持原行为（slim 未带 tzdata，主要靠 TZ 环境变量生效）
ENV TZ=Asia/Shanghai \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# 设置时区（保持原行为；slim 未带 tzdata，主要靠 TZ 环境变量生效）
RUN ln -snf /usr/share/zoneinfo/Asia/Shanghai /etc/localtime \
 && echo 'Asia/Shanghai' > /etc/timezone

WORKDIR /code

# 拷贝依赖（仅 venv，无安装工具链；路径与 builder 一致，console 脚本 shebang 仍有效）
COPY --from=builder /opt/venv /opt/venv

# 拷贝应用代码（.dockerignore 已排除 app/ 下的 __pycache__）
COPY main.py .
COPY app ./app

EXPOSE 80

# uvicorn 是 venv 内的 console 脚本，由 PATH 解析、以 venv 解释器运行
CMD ["uvicorn", "main:server", "--host", "0.0.0.0", "--port", "80"]
