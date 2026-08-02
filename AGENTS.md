# Repository Guidelines

## Agent-Specific Instructions
- 默认使用简体中文回答（除非用户明确要求英文，或为避免歧义需要保留英文术语/命令/代码标识符）。

## Project Structure & Module Organization
- `main.py`: FastAPI entrypoint; registers middleware, error handlers, and routers.
- `app/`: core application package.
  - `app/router/`: API routes (Bing wallpaper endpoints in `app/router/wallpaper/api.py`).
  - `app/server/`: FastAPI singleton + lifespan (Redis connection, log setup).
  - `app/config/`: environment/config loading (`.env`, `.env.prod`, `.env.test`).
  - `app/utils/`, `app/types/`, `app/errors/`, `app/middleware/`: shared utilities, models, and infra.
- `hooks/`: developer hooks (e.g., `hooks/auto-requirements.py`).
- `logs/`: runtime logs (created locally at `logs/log_YYYY-MM-DD.log`).

## Build, Test, and Development Commands
```sh
# 安装依赖（创建 .venv 并生成 uv.lock）
uv sync

# 增删依赖
uv add <package>          # 运行依赖
uv add --dev <package>    # 开发工具（不进生产镜像）
```
- Run locally (requires Redis at `REDIS_URL` from `.env`):
  - `uv run python main.py`
  - `uv run uvicorn main:server --reload`
- Production-style (Unix only): `uv run gunicorn -c gunicorn_config.py main:server`
- Docker:
  - `docker build -t bingwallpaper .`
  - `docker run --rm -p 8000:80 bingwallpaper`

## Coding Style & Naming Conventions
- Python: 4-space indentation, max line length 120.
- Formatting/linting: `uv run isort .`, `uv run ruff format .`, `uv run flake8` (see `.isort.cfg`, `.flake8`).
- Git hooks: `uv run pre-commit install` once; run `uv run pre-commit run --all-files` before opening a PR.
  - Note: a local hook (`hooks/auto-requirements.py`) auto-regenerates `requirements.txt` from `uv.lock` via `uv export`; ensure `uv` is installed and `uv.lock` is committed.

## Testing Guidelines
- No automated test suite is currently checked in.
- Manual smoke checks:
  - `curl -I http://127.0.0.1:8000/wallpaper/bing/last` (expects a `302` redirect)
  - `http://127.0.0.1:8000/docs` (FastAPI interactive docs)

## Commit & Pull Request Guidelines
- Commit messages follow Conventional Commits (as seen in history): `feat: ...`, `fix: ...`, `docs: ...`.
- PRs should include: concise summary, how you tested (commands), and any `.env*`/Redis/config changes.
- Avoid committing `.venv/`, local log files under `logs/`, or machine-specific editor settings.
