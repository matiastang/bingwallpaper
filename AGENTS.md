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
- `hooks/`: developer hooks (e.g., `hooks/auto-requirements.sh`).
- `logs/`: runtime logs (created locally at `logs/log_YYYY-MM-DD.log`).

## Build, Test, and Development Commands
```sh
python3 -m venv venv
source venv/bin/activate
pip3 install -r requirements.txt
```
- Run locally (requires Redis at `REDIS_URL` from `.env`):
  - `python3 main.py`
  - `uvicorn main:server --reload`
- Production-style: `gunicorn -c gunicorn_config.py main:server`
- Docker:
  - `docker build -t bingwallpaper .`
  - `docker run --rm -p 8000:80 bingwallpaper`

## Coding Style & Naming Conventions
- Python: 4-space indentation, max line length 120.
- Formatting/linting: `isort .`, `autopep8`, `flake8` (see `.isort.cfg`, `.flake8`).
- Git hooks: `pre-commit install` once; run `pre-commit run --all-files` before opening a PR.
  - Note: a local hook auto-regenerates `requirements.txt`; ensure a venv is active to avoid noisy diffs.

## Testing Guidelines
- No automated test suite is currently checked in.
- Manual smoke checks:
  - `curl -I http://127.0.0.1:8000/wallpaper/bing/last` (expects a `302` redirect)
  - `http://127.0.0.1:8000/docs` (FastAPI interactive docs)

## Commit & Pull Request Guidelines
- Commit messages follow Conventional Commits (as seen in history): `feat: ...`, `fix: ...`, `docs: ...`.
- PRs should include: concise summary, how you tested (commands), and any `.env*`/Redis/config changes.
- Avoid committing `venv/`, local log files under `logs/`, or machine-specific editor settings.
