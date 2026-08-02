<!--
 * @Author: matiastang
 * @Date: 2025-01-16 18:13:19
 * @LastEditors: matiastang
 * @LastEditTime: 2025-06-25 16:04:09
 * @FilePath: /bingwallpaper/README.md
 * @Description: README
-->
# bingwallpaper

用`FastAPI`实现一个接口，使用自定义策略重定向到`Bing Wallpaper`的壁纸图片地址。可以用来追随`Bing Wallpaper`的壁纸更新。

部署后的效果，如：[获取今日微软bing壁纸](https://api.tdytech.cn/api/wallpaper/bing/last)

## 环境

本项目使用 [`uv`](https://docs.astral.sh/uv/) 管理依赖与虚拟环境，需要 `python3.12+`。当前项目比较简单，对版本没有太高的要求。
```sh
$ python --version
Python 3.12.8
```

安装 `uv`（如尚未安装）：参考 [官方文档](https://docs.astral.sh/uv/getting-started/installation/)。

> 仓库已配置 `.gitattributes`：文本文件统一 `LF` 换行（`*.bat`/`*.cmd`/`*.ps1` 用 `CRLF`），跨平台协作无需关心换行符问题。

## 依赖管理（uv）

创建虚拟环境（`.venv`）并安装全部依赖（含开发工具），同时生成锁文件 `uv.lock`：
```sh
$ uv sync
```

增删依赖（会同步更新 `pyproject.toml` 与 `uv.lock`）：
```sh
$ uv add <package>          # 运行依赖
$ uv add --dev <package>    # 开发工具（不会进入生产镜像）
```

`requirements.txt` 由 `git` 提交钩子 `hooks/auto-requirements.py` 从 `uv.lock` 自动导出（`uv export --frozen --no-dev --no-hashes`），**无需手动维护**，专供 `Docker` / 生产路径使用。依赖真相来源是 `pyproject.toml` + `uv.lock`。

**注意** `gunicorn` 仅在类 `Unix` 环境可用（`Windows` 下不会安装），生产多进程启动时按需使用。

## 依赖说明

* 引入`fastapi`
* 引入`uvicorn`，用于启动`ASGI`服务
`ASGI` 服务器，生产环境可以使用 ['Uvicorn[*]'](https://www.uvicorn.org) 或者 ['Hypercorn[*]'](https://gitlab.com/pgjones/hypercorn)。
* 引入`pydantic`校验参数
* 引入`pydantic_settings`定义配置参数
* 引入`loguru`日志记录
* 引入`redis`数据库
* 引入`isort`整理头文件
* 引入`flake8`、`hacking`、`flake8-chart`格式校验
* 引入`ruff`自动格式化（替代已废弃的 autopep8）
* 引入`mypy`静态类型检查（配合 `types-pytz`、`types-requests` 类型存根）
* 引入`pre-commit`实现`git hooks`的提交审核（已 `pre-commit install`，提交时自动运行 isort/ruff format/flake8/mypy/auto-requirements）
* 引入`gunicorn`优化请求并发性能
* 引入`requests`支持请求

**注意** 这个需求比较小，这里的`redis`未使用链接池。
**注意** 部署时有些库不是必须`install`的，可以省略，如`gunicorn`。`gunicorn`只是用来多进程启动的，如果不需要则可以忽略，需要时再添加也可以。

## 接口

服务部署后提供以下接口（默认监听 `127.0.0.1:8000`）：

| 方法 | 路径 | 说明 | 返回 |
|------|------|------|------|
| `GET` | `/test` | 健康检查 / 联通性测试 | `200`，JSON（`ResponseSuccess`） |
| `GET` | `/wallpaper/bing/last` | 获取今日 Bing 壁纸 | `302`，重定向到 Bing 图片地址 |
| `GET` | `/wallpaper/bing/random/{n}` | 从最近 `n` 张壁纸中随机返回一张 | `302`；`n` 需满足 `1 ≤ n ≤ 8`，否则 `400` |

**示例：**
```sh
# 健康检查
$ curl http://127.0.0.1:8000/test

# 最新壁纸（-L 跟随重定向，直接下载为图片）
$ curl -L http://127.0.0.1:8000/wallpaper/bing/last -o today.jpg

# 只看重定向目标（不下载）
$ curl -sI http://127.0.0.1:8000/wallpaper/bing/last
# → location: https://cn.bing.com/th?id=OHR.xxx_1920x1080.jpg

# 随机壁纸
$ curl -L http://127.0.0.1:8000/wallpaper/bing/random/3 -o random.jpg
```

> `/wallpaper/bing/*` 首次请求会调用 Bing API 并缓存到 Redis（当日过期），后续请求走缓存。
> 启动后也可访问 `http://127.0.0.1:8000/docs` 查看 FastAPI 交互式 API 文档。

## 测试

项目使用 `pytest` 编写测试（位于 `tests/`，覆盖路由 / redis_util / time_util / http_response / wallpaper_types / errors），用 `httpx` 做 ASGI 客户端、`fakeredis` 模拟 Redis。运行测试：
```sh
$ uv run pytest
```

测试、lint、类型检查会在 `CI` 中自动执行（见下文「CI/CD」）。

## 启动

项目支持多种启动方式（均通过 `uv run` 在 `.venv` 中执行，无需手动激活）。

### `python` 启动

```sh
# 本地环境（读 .env）
$ uv run python main.py

# 生产环境（读 .env.prod）
$ uv run python main.py --env=prod
```

启动后监听 `127.0.0.1:8000`，日志会输出 `Redis 挂载：成功` 与 `Application startup complete`。

### `uvicorn` 启动

```sh
# 开发热重载
$ uv run uvicorn main:server --reload

# 指定端口 / 环境文件
$ uv run uvicorn main:server --port 8000 --env-file .env.prod
```

### `gunicorn` 启动（Unix / 生产）

> `gunicorn` 仅类 Unix 可用（Windows 不会安装）；生产多进程启动按需使用。

```sh
# 通过参数启动（2 个 worker）
$ uv run gunicorn -w 2 -b 127.0.0.1:8000 -k uvicorn.workers.UvicornWorker main:server

# 通过配置文件启动
$ uv run gunicorn -c gunicorn_config.py main:server
```

- `-w`：工作进程数（通常为 CPU 核数的 2–4 倍）
- `-b`：监听地址与端口
- `-k uvicorn.workers.UvicornWorker`：使用 Uvicorn 工作类
- `main:server`：应用模块与实例名

> 配置文件 `gunicorn_config.py` 会按 `CPU * 2 + 1` 自动设置 worker 数。

## 部署

### 云服务器部署

安装依赖（`uv` 会自动创建虚拟环境 `.venv` 并生成 `uv.lock`）
```sh
$ uv sync
```

> 若服务器尚未安装 `uv`：`curl -LsSf https://astral.sh/uv/install.sh | sh`

确认端口是否被占用
```sh
$ lsof -i:8000
```
没有显示使用了这个端口，则可以在这个端口上面部署。

使用`uvicorn`测试环境运行
```sh
$ uvicorn main:server --port 8000 --env-file .env.test --reload
```

也可以选择后台运行
```sh
$ nohup uvicorn main:server --port 8000 --env-file .env.test >>output.out 2>&1 &
```

查看 / 查询服务进程
```sh
$ ps -ef | grep uvicorn | grep -v grep | awk '{print $2}'
```

### `Docker`镜像

本项目配置了 `Dockerfile`，可本地构建镜像：
```sh
$ docker build -t bingwallpaper .
```

> 注意：`Dockerfile` 不打包 `.env`，运行时通过环境变量注入配置（如 `docker run --env-file .env ...`，或走 `docker-compose` 的 `environment:`）。

## CI/CD

项目通过 GitHub Actions 自动化（配置在 `.github/workflows/`）：

* **`ci.yml`**：`push` / `PR` 到 `main` 时，自动跑 `pre-commit`（isort / ruff format / flake8 / mypy）+ `pytest`。
* **`docker.yml`**：打 `v*` 标签（如 `v0.0.5`）时，自动构建 `linux/amd64` 镜像推送到 `GHCR`，并创建对应的 `GitHub Release`。

发布镜像：
```sh
$ git tag v0.0.5
$ git push origin v0.0.5           # 触发：推 GHCR + 建 Release
$ docker pull ghcr.io/<owner>/bingwallpaper:v0.0.5
```

## 版本说明

### v0.0.5

- 更新版本号为 v0.0.5。
- 迁移依赖管理至 `uv`（`pyproject.toml` + `uv.lock`）；引入 `mypy` 类型检查与 `pytest` 测试套件。
- 新增 `GitHub Actions`：`CI`（lint + 类型检查 + 测试）与 `Docker` 镜像发布到 `GHCR` 并自动建 `Release`。
- 完善并精简 `README` / `DEV` 文档。

### v0.0.4

- 新增`GET /allpaper/bing/random/{n}`接口，随机返回最近`n`张壁纸中的一张。

### v0.0.3

- 更新说明文档。

### v0.0.2

- 添加项目部署后的测试链接。

### v0.0.1

- 实现接口转发到微软必应最新背景图功能，`GET /allpaper/bing/last`接口重定向到最新的今日微软bing壁纸。

## 参考

[获取今日微软bing壁纸](https://api.tdytech.cn/api/wallpaper/bing/last)

[获取微软必应每日背景图](https://matiastang.github.io/article/y7liklme.html)

[Python项目如何优雅的生成依赖文件](https://matiastang.github.io/article/yukb34ys.html)

[Python 格式自动修复](https://matiastang.github.io/article/u1og7vsz.html)

[Python 格式校验](https://matiastang.github.io/article/y8faf61c.html)

[整理头文件](https://matiastang.github.io/article/94w8v0n3.html)

[bing](https://cn.bing.com)
