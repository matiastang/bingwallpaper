# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a FastAPI-based web service that provides a redirecting API for Microsoft Bing daily wallpapers. The service fetches Bing wallpaper information and redirects to the actual image URLs, with Redis caching for performance.

## Important Instructions
- **依赖管理使用 [uv](https://docs.astral.sh/uv/)**：用 `uv sync` 安装依赖、`uv add` 增删依赖，不要直接使用 `pip`/`venv`
- `requirements.txt` 由 `hooks/auto-requirements.py` 从 `uv.lock` 自动导出（供 Docker 使用），**不要手动编辑**；依赖的真相来源是 `pyproject.toml` + `uv.lock`

## Common Commands

### Development Setup
```bash
# 安装 uv（如尚未安装）：https://docs.astral.sh/uv/getting-started/installation/

# 创建虚拟环境（.venv）并安装全部依赖（含 dev 工具），生成 uv.lock
uv sync

# 添加运行依赖
uv add <package>

# 添加开发工具（进入 dev group，不会进入生产镜像）
uv add --dev <package>

# requirements.txt 由 pre-commit 钩子自动从 uv.lock 导出（uv export --no-dev），无需手动生成
```

### Running the Service

> 以下命令通过 `uv run` 在项目虚拟环境 `.venv` 中执行，无需手动激活环境。

**Python direct startup:**
```bash
# Local environment (uses .env)
uv run python main.py

# Production environment (uses .env.prod)
uv run python main.py --env=prod
```

**Uvicorn startup:**
```bash
# Development with auto-reload
uv run uvicorn main:server --reload

# Production with specific env file
uv run uvicorn main:server --port 8000 --env-file .env.prod
```

**Gunicorn startup** (Unix/production only — gunicorn is not installed on Windows):
```bash
# Using parameters
uv run gunicorn -w 2 -b 127.0.0.1:8000 -k uvicorn.workers.UvicornWorker main:server

# Using config file
uv run gunicorn -c gunicorn_config.py main:server
```

### Code Quality Tools
```bash
# Sort imports
uv run isort .

# Auto-format code
uv run autopep8 --max-line-length=120 --diff

# Lint code
uv run flake8 --max-line-length=120

# Run pre-commit hooks
uv run pre-commit run --all-files
```

## Architecture

### Application Structure
- **main.py** - Entry point, creates FastAPI server instance and registers middleware/routes
- **app/server/** - Contains FastAPI singleton pattern implementation with Redis integration
- **app/config/** - Pydantic settings management for environment configuration
- **app/router/** - API route definitions, wallpaper endpoints in `wallpaper/api.py`
- **app/middleware/** - Custom middleware (request timing)
- **app/errors/** - Custom error handlers
- **app/types/** - Type definitions and response models
- **app/utils/** - Utility functions for Redis and time operations

### Key Components

**FastAPI Server Setup:**
- Uses singleton pattern in `app/server/app_server.py`
- Lifespan context manager handles Redis connection setup/teardown
- Daily log rotation with 7-day retention

**Configuration Management:**
- Environment-based config using pydantic-settings
- Supports `.env`, `.env.prod`, `.env.test` files
- Redis URL and key prefix configuration

**Wallpaper API Logic:**
- Fetches from `https://cn.bing.com/HPImageArchive.aspx`
- Caches responses in Redis with daily expiration
- Returns 302 redirects to actual Bing image URLs
- Cache key: 'last' for the most recent wallpaper

### Environment Files
- `.env` - Local development
- `.env.prod` - Production
- `.env.test` - Testing

Required environment variables:
- `APP_*` - Application configuration
- `REDIS_URL` - Redis connection string
- `REDIS_KEY_PREFIX` - Cache key prefix

### Dependencies
依赖由 **uv** 管理（见 `pyproject.toml` + `uv.lock`）。运行依赖：
- **fastapi** - Web framework
- **uvicorn** - ASGI server
- **gunicorn** - Production WSGI server with Uvicorn workers (Unix only)
- **redis** - Caching layer
- **pydantic** / **pydantic-settings** - Data validation and settings
- **loguru** - Structured logging
- **requests** - HTTP client for Bing API

开发工具（isort/autopep8/flake8/pre-commit 等）声明在 `pyproject.toml` 的 `[dependency-groups] dev` 中，不会进入生产镜像。

### Deployment
- Supports Docker deployment (Dockerfile included)；镜像内仍用 `pip install -r requirements.txt`，该文件由 `uv export` 自动生成
- Gunicorn config uses CPU count * 2 + 1 workers
- Background deployment with nohup for cloud servers
