# Development Guide - BingWallpaper API Service

## 项目概述

BingWallpaper是一个基于FastAPI构建的高性能Bing壁纸重定向API服务。该项目的核心功能是从Microsoft Bing官方接口获取每日壁纸信息，并通过Redis缓存优化性能，为用户提供稳定、快速的壁纸访问服务。

**主要特性：**
- 🚀 基于FastAPI的异步高性能Web框架
- 📦 Redis缓存层，提供按日期过期的智能缓存机制
- 🔄 302重定向响应，直接跳转到Bing官方图片URL
- 🎲 支持随机壁纸获取功能
- ⚡ 单例模式的服务器实例管理
- 🛡️ 完善的错误处理和中间件系统
- 🐳 Docker容器化支持
- 📊 请求耗时监控和日志记录

## 技术栈

### 核心框架与库
| 技术栈 | 版本 | 用途描述 |
|--------|------|----------|
| **FastAPI** | 0.115.6 | 现代化异步Web框架，提供自动API文档生成 |
| **Uvicorn** | 0.34.0 | ASGI服务器，支持异步请求处理 |
| **Gunicorn** | 23.0.0 | WSGI服务器，生产环境多进程管理 |
| **Redis** | 5.2.1 | 内存数据库，用于缓存壁纸信息 |
| **Pydantic** | 2.10.5 | 数据验证和序列化库 |
| **pydantic-settings** | 2.7.1 | 环境配置管理 |
| **Loguru** | 0.7.3 | 结构化日志记录库 |
| **requests** | 2.32.3 | HTTP客户端，调用Bing API |

### 开发工具与质量控制
| 工具 | 版本 | 用途描述 |
|------|------|----------|
| **pre-commit** | 4.0.1 | Git提交前代码质量检查（已 install，触发 isort/ruff format/flake8/mypy/auto-requirements） |
| **isort** | 5.13.2 | Python导入语句排序 |
| **ruff** | ≥0.16 | 代码格式化工具（替代已废弃的 autopep8） |
| **flake8** | 7.1.1 | 代码规范检查工具 |
| **mypy** | ≥2.3 | 静态类型检查（启用 pydantic 插件，配合 types-pytz/types-requests） |
| **pytest** | ≥9.1 | 测试框架（配合 pytest-asyncio/httpx/fakeredis） |
| **python-dotenv** | 1.0.1 | 环境变量管理 |

### 时间与时区处理
| 库 | 版本 | 用途描述 |
|-----|------|----------|
| **pytz** | 2024.2 | 时区处理，支持上海时区的缓存过期计算 |

## 项目架构

### 整体架构设计

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Client        │    │   FastAPI       │    │   Bing API      │
│   (浏览器/应用)  │────│   Server        │────│   (官方接口)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                               │
                               │
                       ┌─────────────────┐
                       │   Redis Cache   │
                       │   (缓存层)       │
                       └─────────────────┘
```

**架构特点：**
1. **单例服务器模式**: 使用Singleton模式管理FastAPI实例，确保全局唯一的Redis连接
2. **异步上下文管理**: 通过lifespan上下文管理器处理应用启动和关闭时的资源管理
3. **分层架构设计**: 清晰的模块分层，包括路由层、业务逻辑层、工具层和配置层
4. **中间件管道**: 统一的请求处理管道，包含耗时统计和CORS支持

### 目录结构

```
bingwallpaper/
├── app/                              # 应用核心代码
│   ├── __init__.py                   # 应用包初始化
│   ├── config/                       # 配置管理模块
│   │   ├── __init__.py              # 配置初始化和实例化
│   │   ├── app_config.py            # 应用配置模型定义
│   │   └── validate_template_config.py # 验证模板配置
│   ├── errors/                       # 错误处理模块
│   │   ├── __init__.py              # 错误处理器注册
│   │   ├── app_error.py             # 全局应用错误处理
│   │   ├── http_error.py            # HTTP错误处理
│   │   └── validation_error.py      # 数据验证错误处理
│   ├── middleware/                   # 中间件模块
│   │   ├── __init__.py              # 中间件注册管理
│   │   └── usetime_middleware.py    # 请求耗时统计中间件
│   ├── router/                       # 路由模块
│   │   ├── __init__.py              # 路由注册列表
│   │   └── wallpaper/               # 壁纸相关路由
│   │       ├── __init__.py          # 壁纸路由初始化
│   │       └── api.py               # 壁纸API端点实现
│   ├── server/                       # 服务器管理模块
│   │   ├── __init__.py              # 服务器模块初始化
│   │   ├── app_fastapi.py           # 扩展的FastAPI类
│   │   └── app_server.py            # 服务器单例实现
│   ├── types/                        # 类型定义模块
│   │   ├── __init__.py              # 类型模块初始化
│   │   ├── enum_types.py            # 枚举类型定义
│   │   ├── redis_types.py           # Redis相关类型
│   │   ├── wallpaper_types.py       # 壁纸数据模型
│   │   └── response/                # 响应类型定义
│   │       ├── __init__.py          # 响应类型初始化
│   │       └── http_response.py     # HTTP响应模型
│   └── utils/                        # 工具函数模块
│       ├── __init__.py              # 工具模块初始化
│       ├── redis_util.py            # Redis操作工具
│       └── time_util.py             # 时间处理工具
├── hooks/                            # Git钩子脚本
│   └── auto-requirements.py         # 自动生成 requirements.txt（uv export）
├── tests/                            # 测试套件（pytest）
│   ├── conftest.py                  # 公共 fixture（httpx ASGI 客户端）
│   ├── test_api.py                  # 路由测试
│   ├── test_redis_util.py           # Redis 工具测试（fakeredis）
│   ├── test_errors.py               # 异常处理器测试
│   ├── test_http_response.py        # 响应模型测试
│   ├── test_time_util.py            # 时间工具测试
│   └── test_wallpaper_types.py      # 壁纸模型测试
├── .github/workflows/               # GitHub Actions
│   ├── ci.yml                       # CI：lint + 类型检查 + 测试（main 触发）
│   └── docker.yml                   # 打 tag 推 GHCR + 建 Release
├── logs/                             # 日志文件目录
├── main.py                           # 应用入口文件
├── pyproject.toml                    # 依赖与工具配置真相源（uv）
├── uv.lock                          # uv 锁文件（入库）
├── requirements.txt                  # 自动生成（勿手改，供 Docker pip install）
├── gunicorn_config.py               # Gunicorn生产配置
├── Dockerfile                        # Docker容器配置（不打包 .env）
├── docker-compose.yml               # Docker Compose 编排
├── .gitattributes                   # 换行符规范（LF）
├── .env                             # 本地环境变量
├── .env.prod                        # 生产环境变量
├── .env.test                        # 测试环境变量
├── .pre-commit-config.yaml          # 代码质量检查配置
└── CLAUDE.md                        # 项目说明文档
```

### 核心模块说明

#### 1. 服务器管理模块 (`app/server/`)

**app_server.py - 服务器单例实现**
- 实现Singleton设计模式，确保应用全局唯一FastAPI实例
- 通过`@asynccontextmanager`装饰器管理应用生命周期
- 自动配置日志轮转（每日0点轮转，保留7天）
- 管理Redis连接的创建和销毁

**app_fastapi.py - 扩展FastAPI类**
- 继承FastAPI类，添加Redis实例属性
- 为全局Redis访问提供类型安全的接口

#### 2. 配置管理模块 (`app/config/`)

**app_config.py - 配置模型**
```python
class AppConfigSettings(BaseSettings):
    # 应用配置
    app_version: str = ""
    app_env: str = ""
    app_name: str = ""
    app_host: str = ""
    app_port: int = 8000
    app_debug: bool = False

    # Redis配置
    redis_url: str = ""
    redis_key_prefix: str = ""
```

**__init__.py - 配置初始化**
- 使用`@lru_cache`装饰器缓存配置实例
- 支持命令行参数解析（`--env`和`--env-file`）
- 智能环境文件加载（.env, .env.prod, .env.test）

#### 3. 路由模块 (`app/router/`)

**wallpaper/api.py - 核心业务逻辑**

主要端点：
- `GET /wallpaper/bing/last` - 获取最新壁纸
- `GET /wallpaper/bing/random/{n}` - 随机获取最近n张壁纸中的一张

**缓存策略：**
- 使用Redis存储壁纸信息的JSON序列化数据
- 缓存键：`last` (最新壁纸), `random_{n}` (随机壁纸)
- 过期时间：当天剩余时间（上海时区）

#### 4. 数据类型模块 (`app/types/`)

**wallpaper_types.py - 壁纸数据模型**
```python
class BingWallpaperImage(BaseModel):
    startdate: str          # 开始日期
    fullstartdate: str      # 完整开始日期
    enddate: str           # 结束日期
    url: str               # 图片URL路径
    urlbase: str           # URL基础路径
    copyright: str         # 版权信息
    copyrightlink: str     # 版权链接
    title: str             # 标题
    # ... 其他字段
```

**response/http_response.py - 统一响应模型**
```python
class HttpResponse(BaseModel):
    code: int = 200
    msg: str = "处理成功"
    data: Any | None
    additional: Additional  # 包含时间戳等额外信息
```

#### 5. 工具模块 (`app/utils/`)

**redis_util.py - Redis操作封装**
- `set_cache()`: 设置缓存，支持过期时间
- `get_cache()`: 获取缓存
- `del_cache()`: 删除缓存
- 自动JSON序列化/反序列化处理

**time_util.py - 时间处理工具**
- `get_remaining_seconds_in_day()`: 计算当天剩余秒数
- 支持多时区处理（UTC、上海时区）

#### 6. 中间件模块 (`app/middleware/`)

**usetime_middleware.py - 请求耗时中间件**
- 记录每个请求的处理时间
- 在响应头中添加`X-Process-Time`字段

**CORS中间件配置**
- 允许所有来源的跨域请求
- 支持所有HTTP方法和头部
- 配置预检请求缓存时间

#### 7. 错误处理模块 (`app/errors/`)

**完善的异常处理链：**
- `RequestValidationError`: 请求参数验证错误
- `ValidationError`: Pydantic数据验证错误
- `StarletteHTTPException`: HTTP异常
- `Exception`: 全局系统异常

## 业务逻辑详解

### 主要业务流程

#### 1. 获取最新壁纸流程

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI
    participant Redis
    participant BingAPI

    Client->>FastAPI: GET /wallpaper/bing/last
    FastAPI->>Redis: 检查缓存 key='last'

    alt 缓存存在且有效
        Redis-->>FastAPI: 返回缓存的壁纸数据
        FastAPI->>FastAPI: 解析JSON数据
        FastAPI-->>Client: 302重定向到壁纸URL
    else 缓存不存在或过期
        FastAPI->>BingAPI: 请求最新壁纸信息
        BingAPI-->>FastAPI: 返回壁纸数据
        FastAPI->>Redis: 缓存壁纸数据(过期时间=当天剩余时间)
        FastAPI-->>Client: 302重定向到壁纸URL
    end
```

#### 2. 随机壁纸获取流程

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI
    participant Redis
    participant BingAPI
    participant Random

    Client->>FastAPI: GET /wallpaper/bing/random/{n}
    FastAPI->>FastAPI: 验证参数n (1≤n≤8)
    FastAPI->>Redis: 检查缓存 key='random_{n}'

    alt 缓存存在
        Redis-->>FastAPI: 返回缓存的壁纸数组
        FastAPI->>Random: 随机选择一张壁纸
        FastAPI-->>Client: 302重定向到随机壁纸URL
    else 缓存不存在
        FastAPI->>BingAPI: 请求最近n张壁纸
        BingAPI-->>FastAPI: 返回壁纸数据数组
        FastAPI->>Redis: 缓存壁纸数据
        FastAPI->>Random: 随机选择一张壁纸
        FastAPI-->>Client: 302重定向到随机壁纸URL
    end
```

### API接口文档

#### 基础信息
- **Base URL**: `http://localhost:8000`
- **响应格式**: JSON (错误) / 302重定向 (成功)
- **认证方式**: 无需认证

#### 端点详情

**1. 测试接口**
```http
GET /test
```

**响应示例：**
```json
{
    "code": 200,
    "msg": "处理成功",
    "data": "Hello tdy time: 1642410000.123456 cpu count: 8",
    "additional": {
        "time": "2025-01-17 10:30:00",
        "timestamp": 1642410000.123456
    }
}
```

**2. 获取最新壁纸**
```http
GET /wallpaper/bing/last
```

**成功响应：**
- **状态码**: 302 Found
- **Location**: `https://cn.bing.com/th?id=OHR.example_1920x1080.jpg&rf=LaDigue_1920x1080.jpg`

**错误响应：**
```json
{
    "code": 500,
    "msg": "获取壁纸失败",
    "data": null,
    "additional": {
        "time": "2025-01-17 10:30:00",
        "timestamp": 1642410000.123456
    }
}
```

**3. 获取随机壁纸**
```http
GET /wallpaper/bing/random/{n}
```

**路径参数：**
- `n` (integer): 随机范围，从最近n张壁纸中选择，取值范围 1-8

**成功响应：**
- **状态码**: 302 Found
- **Location**: 随机选择的壁纸URL

**错误响应：**
```json
{
    "code": 400,
    "msg": "参数n必须大于0" | "参数n不能超过8",
    "data": null,
    "additional": {
        "time": "2025-01-17 10:30:00",
        "timestamp": 1642410000.123456
    }
}
```

### 数据模型

#### Bing壁纸图片模型
```python
class BingWallpaperImage(BaseModel):
    startdate: str          # 图片开始日期，格式: "20250117"
    fullstartdate: str      # 完整开始日期，格式: "202501170800"
    enddate: str           # 图片结束日期，格式: "20250118"
    url: str               # 图片URL路径，如: "/th?id=OHR.example_1920x1080.jpg"
    urlbase: str           # URL基础路径，用于构建不同分辨率
    copyright: str         # 版权信息和图片描述
    copyrightlink: str     # 版权相关链接
    title: str             # 图片标题
    quiz: str              # 相关问答信息URL
    wp: bool               # 是否为壁纸
    hsh: str               # 图片哈希值
    drk: int               # 暗色主题相关参数
    top: int               # 图片顶部偏移
    bot: int               # 图片底部偏移
    hs: List[Any]          # 热点信息数组
```

#### Redis缓存数据结构

**缓存键规则：**
- 最新壁纸: `{REDIS_KEY_PREFIX}last`
- 随机壁纸: `{REDIS_KEY_PREFIX}random_{n}`

**缓存值格式：**
```json
[
    {
        "startdate": "20250117",
        "fullstartdate": "202501170800",
        "enddate": "20250118",
        "url": "/th?id=OHR.example_1920x1080.jpg&rf=LaDigue_1920x1080.jpg",
        "urlbase": "/th?id=OHR.example",
        "copyright": "雪山中的小镇，瑞士 (© example/Getty Images)",
        "copyrightlink": "https://www.bing.com/search?q=瑞士&form=hpcapt",
        "title": "",
        "quiz": "/search?q=Bing+homepage+quiz&filters=WQOskey:",
        "wp": true,
        "hsh": "abc123def456",
        "drk": 1,
        "top": 1,
        "bot": 1,
        "hs": []
    }
]
```

## 开发指南

### 环境配置

#### 1. 系统要求
- Python 3.12+
- Redis 5.0+
- Git (用于代码版本控制)

#### 2. 依赖安装

**安装依赖（uv）：**
```bash
# 创建虚拟环境 .venv 并安装全部依赖（含开发工具），生成 uv.lock
uv sync

# 初始化 pre-commit 钩子（pre-commit 已包含在 dev 依赖中；提交时自动运行 isort / ruff format / flake8 / mypy / auto-requirements 五个钩子）
uv run pre-commit install
```

> 增删依赖：`uv add <包>`（运行依赖）、`uv add --dev <包>`（开发工具）。`requirements.txt` 由提交钩子 `hooks/auto-requirements.py` 从 `uv.lock` 自动导出，无需手动维护。

#### 3. 环境变量配置

**本地开发 (.env):**
```bash
# 应用配置
APP_ENV=local
APP_NAME=MT_BINGWALLPAPER
APP_PORT=8000
APP_HOST=127.0.0.1
APP_VERSION=v0.0.5
APP_DEBUG=true

# Redis配置
REDIS_URL=redis://:@127.0.0.1:6379/0
REDIS_KEY_PREFIX=mt:bingwallpaper:
```

**生产环境 (.env.prod):**
```bash
# 应用配置
APP_ENV=prod
APP_NAME=MT_BINGWALLPAPER
APP_PORT=8000
APP_HOST=127.0.0.1
APP_VERSION=v0.0.5
APP_DEBUG=false

# Redis配置
REDIS_URL=redis://:password@redis-server:6379/0
REDIS_KEY_PREFIX=mt:bingwallpaper:
```

#### 4. Redis服务启动

**macOS (使用Homebrew):**
```bash
# 安装Redis
brew install redis

# 启动Redis服务
brew services start redis

# 或者前台运行
redis-server
```

**Ubuntu/Debian:**
```bash
# 安装Redis
sudo apt-get update
sudo apt-get install redis-server

# 启动Redis服务
sudo systemctl start redis-server
sudo systemctl enable redis-server
```

**Docker方式:**
```bash
# 运行Redis容器
docker run --name redis-bingwallpaper -p 6379:6379 -d redis:alpine
```

### 开发流程

#### 1. 启动开发服务

**Python直接启动（推荐用于开发）:**
```bash
# 本地环境启动
python3 main.py

# 指定环境启动
python3 main.py --env=prod
```

**Uvicorn启动（支持热重载）:**
```bash
# 开发环境启动，支持自动重载
uvicorn main:server --reload --host 127.0.0.1 --port 8000

# 生产环境启动
uvicorn main:server --host 0.0.0.0 --port 8000 --env-file .env.prod
```

#### 2. 访问API文档

启动服务后，可以通过以下URL访问：

- **主页测试接口**: http://localhost:8000/test
- **最新壁纸**: http://localhost:8000/wallpaper/bing/last
- **随机壁纸**: http://localhost:8000/wallpaper/bing/random/3
- **API文档**: http://localhost:8000/docs (Swagger UI)
- **ReDoc文档**: http://localhost:8000/redoc

### 编码规范

> 仓库已配置 `.gitattributes`：文本文件统一 `LF` 换行（`*.bat`/`*.cmd`/`*.ps1` 用 `CRLF`），跨平台协作无需关心换行符。

#### 1. Python代码规范

**导入顺序 (使用isort):**
```python
# 标准库导入
import json
import time
from datetime import datetime

# 第三方库导入
import requests
from fastapi import APIRouter
from loguru import logger

# 项目内部导入
from app.types.wallpaper_types import BingWallpaperImage
from app.utils import redis_util
```

**代码格式化 (ruff format):**
- 最大行长度: 120字符
- 使用4个空格缩进
- 函数和类之间用两个空行分隔

**命名规范：**
- 变量和函数: `snake_case`
- 类名: `PascalCase`
- 常量: `UPPER_SNAKE_CASE`
- 模块名: `snake_case`

#### 2. 类型注解

```python
# 函数类型注解
async def get_bing_wallpaper(idx: int = 0, num: int = 1) -> list[BingWallpaperImage]:
    pass

# 变量类型注解
cache_key: str = f'random_{n}'
wallpapers: list[BingWallpaperImage] = []
```

#### 3. 文档字符串

```python
async def get_bing_wallpaper(idx: int = 0, num: int = 1):
    """
    获取bingwallpaper的壁纸信息

    Args:
        idx (int, optional): 图片索引. Defaults to 0.
        num (int, optional): 图片数量. Defaults to 1.

    Returns:
        list[BingWallpaperImage]: 图片列表
    """
    pass
```

### 常见开发任务

#### 1. 添加新的API端点

**步骤：**

1. 在`app/router/wallpaper/api.py`中添加新的路由函数：
```python
@router.get('/history/{days}')
async def get_bing_wallpaper_history(days: int) -> HttpResponse:
    """获取历史壁纸"""
    if days <= 0 or days > 30:
        return ResponseFail('天数必须在1-30之间', 400)

    # 业务逻辑实现
    pass
```

2. 如果需要新的数据模型，在`app/types/`中定义：
```python
class WallpaperHistoryRequest(BaseModel):
    days: int = Field(ge=1, le=30, description="历史天数")
    resolution: str = Field(default="1920x1080", description="分辨率")
```

3. 代码质量检查（通常由 `pre-commit` 与 `CI` 自动执行；如需手动全量检查）：
```bash
uv run pre-commit run --all-files     # isort / ruff format / flake8 / mypy
uv run pytest                         # 运行测试
```

#### 2. 修改缓存策略

**示例：添加按分辨率缓存**

1. 修改缓存键生成逻辑：
```python
# app/router/wallpaper/api.py
def get_cache_key(endpoint: str, **kwargs) -> str:
    """生成缓存键"""
    base_key = endpoint
    if kwargs:
        params = '_'.join(f"{k}_{v}" for k, v in sorted(kwargs.items()))
        base_key = f"{endpoint}_{params}"
    return base_key

# 使用示例
cache_key = get_cache_key('last', resolution='1920x1080')
```

2. 更新缓存存储逻辑：
```python
# 支持多分辨率缓存
async def cache_wallpaper_with_resolution(wallpapers: list[BingWallpaperImage],
                                         resolution: str = "1920x1080"):
    for wallpaper in wallpapers:
        # 为每个分辨率创建单独的缓存项
        cache_key = get_cache_key('wallpaper', id=wallpaper.hsh, resolution=resolution)
        # ... 缓存逻辑
```

#### 3. 添加新的中间件

**创建自定义中间件：**

1. 在`app/middleware/`中创建新的中间件文件：
```python
# app/middleware/rate_limit_middleware.py
import time
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_requests: int = 100, time_window: int = 60):
        super().__init__(app)
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = {}

    async def dispatch(self, request: Request, call_next) -> Response:
        client_ip = request.client.host
        current_time = time.time()

        # 清理过期记录
        if client_ip in self.requests:
            self.requests[client_ip] = [
                req_time for req_time in self.requests[client_ip]
                if current_time - req_time < self.time_window
            ]
        else:
            self.requests[client_ip] = []

        # 检查请求频率
        if len(self.requests[client_ip]) >= self.max_requests:
            raise HTTPException(status_code=429, detail="Too Many Requests")

        # 记录当前请求
        self.requests[client_ip].append(current_time)

        response = await call_next(request)
        return response
```

2. 在`app/middleware/__init__.py`中注册：
```python
from .rate_limit_middleware import RateLimitMiddleware

def registerMiddlewareHandle(server: FastAPI):
    # 添加限流中间件
    server.add_middleware(RateLimitMiddleware, max_requests=100, time_window=60)
    # ... 其他中间件
```

#### 4. 扩展配置管理

**添加新的配置项：**

1. 在`app/config/app_config.py`中添加配置字段：
```python
class AppConfigSettings(BaseSettings):
    # 现有配置...

    # 新增配置
    bing_api_timeout: int = 30
    cache_default_ttl: int = 3600
    enable_request_logging: bool = True
    max_wallpaper_history: int = 30

    class Config:
        env_file = ".env"
        case_sensitive = False
```

2. 在环境文件中添加对应的环境变量：
```bash
# .env
BING_API_TIMEOUT=30
CACHE_DEFAULT_TTL=3600
ENABLE_REQUEST_LOGGING=true
MAX_WALLPAPER_HISTORY=30
```

#### 5. 添加新的工具函数

**创建图片处理工具：**

```python
# app/utils/image_util.py
from typing import Tuple
import requests
from io import BytesIO
from PIL import Image

async def get_image_info(image_url: str) -> dict:
    """获取图片基本信息"""
    try:
        response = requests.get(image_url, timeout=10)
        if response.status_code == 200:
            image = Image.open(BytesIO(response.content))
            return {
                "width": image.width,
                "height": image.height,
                "format": image.format,
                "size": len(response.content)
            }
    except Exception as e:
        logger.error(f"获取图片信息失败: {e}")
    return {}

def build_wallpaper_url(url_base: str, resolution: str = "1920x1080") -> str:
    """构建指定分辨率的壁纸URL"""
    return f"https://cn.bing.com{url_base}_{resolution}.jpg&rf=LaDigue_{resolution}.jpg"
```

## 测试策略

项目使用 `pytest` 编写自动化测试（位于 `tests/`），依赖 `pytest-asyncio`、`httpx`、`fakeredis`（均在 dev 组，不进生产镜像）。

### 测试组织

| 文件 | 覆盖范围 |
|------|---------|
| `tests/conftest.py` | 公共 fixture：`httpx.ASGITransport` + `AsyncClient` 直连 FastAPI app（不触发 lifespan、不连真实 Redis） |
| `tests/test_api.py` | 路由：`/test`、`/wallpaper/bing/last`（缓存命中/未命中/Bing 空返回）、`/random/{n}`（参数校验/正常） |
| `tests/test_redis_util.py` | set/get/del、过期、JSON 序列化、空值短路、key 前缀（用 `fakeredis`） |
| `tests/test_errors.py` | HTTP 404/405/其他、全局异常 CORS 头、错误翻译 |
| `tests/test_http_response.py` | ResponseSuccess/ResponseFail/字段默认值 |
| `tests/test_time_util.py` | 各时区剩余秒数、未知时区抛 ValueError |
| `tests/test_wallpaper_types.py` | 模型构造、url 校验、必填字段 |

### Mock 策略

- **Redis**：`test_redis_util.py` 用 `fakeredis`（`FakeRedis`）替换全局单例的 redis 连接，测真实 set/get 行为；路由测试用 `AsyncMock` patch `redis_util.get_cache`/`set_cache`，不碰真实 Redis。
- **Bing API**：路由测试 patch `get_bing_wallpaper` 返回构造数据，避免真实外网请求。

### 运行测试

```bash
# 运行全部测试
uv run pytest

# 运行单个文件 / 详细输出
uv run pytest tests/test_api.py -v
```

> 测试已在 `CI`（`.github/workflows/ci.yml`）中随 `pre-commit` 在 main 的 push/PR 上自动执行。

### 性能测试（可选）

如需压测，可用 `locust`（不在默认依赖中，按需运行）：
```bash
uvx locust -f tests/performance/locustfile.py --host=http://localhost:8000
```

## CI/CD

项目通过 GitHub Actions 自动化（配置在 `.github/workflows/`）。

### 持续集成（ci.yml）

`push` / `PR` 到 `main` 时触发：
1. `uv sync` 安装依赖
2. `pre-commit run --all-files`：isort / ruff format / flake8 / **mypy 类型检查** / auto-requirements
3. `uv run pytest` 运行测试

### 镜像发布（docker.yml）

打 `v*` 标签（如 `v0.0.5`）时触发：
1. 构建 `linux/amd64` 镜像
2. 推送到 `GHCR`（`ghcr.io/<owner>/bingwallpaper:<tag>` + `latest`，用内置 `GITHUB_TOKEN` 认证）
3. 自动创建 `GitHub Release`（含 changelog 与 `docker pull` 命令）

发布流程：
```bash
git tag v0.0.5
git push origin v0.0.5
docker pull ghcr.io/<owner>/bingwallpaper:v0.0.5
```

> 首次推送后，GHCR 包默认 private，可在仓库 Packages 页面改为 public。

## 部署说明

### 开发环境部署

**使用Uvicorn（开发/测试）：**
```bash
# 基本启动
uvicorn main:server --reload

# 指定配置启动
uvicorn main:server --host 0.0.0.0 --port 8000 --env-file .env.prod

# 后台运行
nohup uvicorn main:server --host 0.0.0.0 --port 8000 &
```

### 生产环境部署

#### 1. 使用Gunicorn部署

**基本配置：**
```bash
# 使用配置文件启动
gunicorn -c gunicorn_config.py main:server

# 直接指定参数启动
gunicorn -w 4 -k uvicorn.workers.UvicornWorker \
         -b 0.0.0.0:8000 \
         --timeout 120 \
         --max-requests 1000 \
         --max-requests-jitter 100 \
         main:server
```

**生产环境gunicorn配置优化：**
```python
# gunicorn_config.py - 生产环境配置
import multiprocessing

# 基本配置
bind = "0.0.0.0:8000"
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "uvicorn.workers.UvicornWorker"
worker_connections = 1000

# 性能优化
max_requests = 1000
max_requests_jitter = 100
timeout = 120
keepalive = 5

# 日志配置
accesslog = "logs/gunicorn_access.log"
errorlog = "logs/gunicorn_error.log"
loglevel = "info"

# 进程管理
preload_app = True
daemon = False
```

#### 2. Docker容器化部署

> 仓库自带的 `Dockerfile` 是简化版（`WORKDIR /code`、`uvicorn` 启动、**不打包 `.env`**，运行时用环境变量注入）。下面是一份可选的「生产增强」示例（非 root 用户、健康检查、gunicorn），仅供参考，并非实际使用的 Dockerfile。

**Dockerfile优化（可选增强）：**
```dockerfile
FROM python:3.12-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建非root用户
RUN useradd --create-home --shell /bin/bash app
RUN chown -R app:app /app
USER app

# 健康检查
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/test || exit 1

# 启动命令
CMD ["gunicorn", "-c", "gunicorn_config.py", "main:server"]
```

**Docker Compose部署：**
```yaml
# docker-compose.yml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - APP_ENV=prod
    volumes:
      - ./logs:/app/logs
    depends_on:
      - redis
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - app
    restart: unless-stopped

volumes:
  redis_data:
```

**Nginx反向代理配置：**
```nginx
# nginx.conf
upstream bingwallpaper {
    server app:8000;
}

server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;

    location / {
        proxy_pass http://bingwallpaper;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 超时设置
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # 健康检查
    location /health {
        proxy_pass http://bingwallpaper/test;
        access_log off;
    }
}
```

#### 3. 云平台部署

**使用systemd管理服务（Ubuntu/CentOS）：**
```ini
# /etc/systemd/system/bingwallpaper.service
[Unit]
Description=BingWallpaper API Service
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/opt/bingwallpaper
Environment=PATH=/opt/bingwallpaper/.venv/bin
ExecStart=/opt/bingwallpaper/.venv/bin/gunicorn -c gunicorn_config.py main:server
ExecReload=/bin/kill -s HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

**启动和管理服务：**
```bash
# 重载systemd配置
sudo systemctl daemon-reload

# 启动服务
sudo systemctl start bingwallpaper

# 设置开机自启
sudo systemctl enable bingwallpaper

# 查看服务状态
sudo systemctl status bingwallpaper

# 查看日志
journalctl -u bingwallpaper -f
```

### 监控和维护

#### 1. 日志管理

**日志轮转配置：**
```python
# 应用日志配置（已在app_server.py中配置）
logger.add(
    "logs/log_{time:YYYY-MM-DD}.log",
    rotation="00:00",      # 每天午夜轮转
    retention="7 days",    # 保留7天
    level="INFO",          # 日志级别
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
)
```

**系统日志轮转（logrotate）：**
```bash
# /etc/logrotate.d/bingwallpaper
/opt/bingwallpaper/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 www-data www-data
    postrotate
        systemctl reload bingwallpaper
    endscript
}
```

#### 2. 性能监控

**应用指标监控：**
```python
# app/middleware/metrics_middleware.py
import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from prometheus_client import Counter, Histogram

REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration')

class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        response = await call_next(request)

        duration = time.time() - start_time
        REQUEST_COUNT.labels(method=request.method, endpoint=request.url.path).inc()
        REQUEST_DURATION.observe(duration)

        return response
```

#### 3. 健康检查

**健康检查端点：**
```python
# main.py - 添加健康检查
@server.get("/health")
async def health_check():
    """健康检查端点"""
    try:
        # 检查Redis连接
        await server.redis.ping()

        # 检查Bing API可访问性
        response = requests.get("https://cn.bing.com", timeout=5)
        api_healthy = response.status_code == 200

        return {
            "status": "healthy",
            "timestamp": time.time(),
            "redis": "connected",
            "bing_api": "accessible" if api_healthy else "unreachable"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": time.time()
        }
```

## 故障排查

### 常见问题及解决方案

#### 1. Redis连接问题

**问题症状：**
- 应用启动时报错：`redis.exceptions.ConnectionError`
- 日志显示：`Redis 挂载失败`

**排查步骤：**
```bash
# 1. 检查Redis服务状态
redis-cli ping
# 期望返回: PONG

# 2. 检查Redis进程
ps aux | grep redis

# 3. 检查端口占用
netstat -tlnp | grep 6379

# 4. 检查Redis配置
redis-cli config get "*"
```

**解决方案：**
```bash
# 启动Redis服务
sudo systemctl start redis

# 或者Docker启动
docker run -d -p 6379:6379 redis:alpine

# 检查防火墙设置
sudo ufw allow 6379

# 检查Redis配置文件
sudo vim /etc/redis/redis.conf
# 确保bind配置正确
```

#### 2. Bing API访问超时

**问题症状：**
- 获取壁纸时超时
- 日志显示：`requests.exceptions.Timeout`

**排查步骤：**
```bash
# 1. 测试网络连接
curl -I "https://cn.bing.com/HPImageArchive.aspx?format=js&idx=0&n=1"

# 2. 检查DNS解析
nslookup cn.bing.com

# 3. 测试从服务器访问
wget --timeout=10 "https://cn.bing.com/HPImageArchive.aspx?format=js&idx=0&n=1"
```

**解决方案：**
```python
# 增加超时时间和重试机制
import time
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
async def get_bing_wallpaper_with_retry(idx: int = 0, num: int = 1):
    """带重试的获取壁纸函数"""
    try:
        response = requests.get(
            'https://cn.bing.com/HPImageArchive.aspx',
            params={'format': 'js', 'idx': idx, 'n': num},
            timeout=30,  # 增加超时时间
            headers={'User-Agent': 'Mozilla/5.0 (compatible; BingWallpaperAPI/1.0)'}
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"请求Bing API失败: {e}")
        raise
```

#### 3. 内存占用过高

**问题症状：**
- 服务器内存使用率持续上升
- 出现OOM错误

**排查步骤：**
```bash
# 1. 检查进程内存占用
ps aux --sort=-%mem | head

# 2. 检查Redis内存使用
redis-cli info memory

# 3. 使用内存分析工具
uvx memory-profiler
python -m memory_profiler main.py
```

**解决方案：**
```python
# 1. 限制Redis内存使用
# redis.conf
maxmemory 256mb
maxmemory-policy allkeys-lru

# 2. 优化代码中的内存使用
import gc

async def get_bing_wallpaper_optimized(idx: int = 0, num: int = 1):
    """优化内存使用的版本"""
    try:
        response = requests.get(url, params=params, stream=True)
        data = response.json()

        # 处理完后立即释放
        response.close()

        # 强制垃圾回收
        gc.collect()

        return data
    finally:
        # 确保资源释放
        if 'response' in locals():
            response.close()
```

#### 4. 高并发下的性能问题

**问题症状：**
- 响应时间增长
- 出现大量502/503错误
- CPU使用率过高

**排查步骤：**
```bash
# 1. 检查系统负载
top
htop

# 2. 检查网络连接
ss -tuln

# 3. 分析应用日志
tail -f logs/log_*.log | grep "ERROR\|WARN"
```

**解决方案：**

**1. 优化Gunicorn配置：**
```python
# gunicorn_config.py
import multiprocessing

# 根据CPU核心数调整worker数量
workers = min(multiprocessing.cpu_count() * 2 + 1, 8)

# 异步worker
worker_class = "uvicorn.workers.UvicornWorker"

# 连接池配置
worker_connections = 1000
max_requests = 2000
max_requests_jitter = 200

# 超时配置
timeout = 60
keepalive = 5
```

**2. 添加连接池和限流：**
```python
# app/utils/http_client.py
import httpx
import asyncio
from asyncio import Semaphore

class HTTPClient:
    def __init__(self, max_connections: int = 20):
        self.semaphore = Semaphore(max_connections)
        self.client = httpx.AsyncClient(
            timeout=30.0,
            limits=httpx.Limits(
                max_keepalive_connections=10,
                max_connections=max_connections
            )
        )

    async def get(self, url: str, **kwargs):
        async with self.semaphore:
            return await self.client.get(url, **kwargs)

# 全局HTTP客户端实例
http_client = HTTPClient()
```

#### 5. 缓存穿透问题

**问题症状：**
- Redis缓存未命中率过高
- 频繁请求Bing API
- 响应时间不稳定

**排查步骤：**
```bash
# 检查Redis缓存命中率
redis-cli info stats | grep keyspace

# 检查缓存键的分布
redis-cli --scan --pattern "mt:bingwallpaper:*"
```

**解决方案：**
```python
# 实现空值缓存，防止缓存穿透
async def get_wallpaper_with_null_cache(cache_key: str):
    """带空值缓存的获取壁纸"""
    cached_value = await redis_util.get_cache(cache_key)

    # 检查是否为空值缓存
    if cached_value == "NULL":
        logger.info(f"空值缓存命中: {cache_key}")
        return None

    if cached_value:
        try:
            return json.loads(cached_value)
        except json.JSONDecodeError:
            # 缓存数据损坏，删除缓存
            await redis_util.del_cache(cache_key)

    # 获取新数据
    try:
        wallpapers = await get_bing_wallpaper()
        if wallpapers:
            json_str = json.dumps([w.model_dump() for w in wallpapers])
            await redis_util.set_cache(cache_key, json_str, ex=get_remaining_seconds_in_day())
            return wallpapers
        else:
            # 缓存空值，防止缓存穿透
            await redis_util.set_cache(cache_key, "NULL", ex=300)  # 5分钟过期
            return None
    except Exception as e:
        logger.error(f"获取壁纸失败: {e}")
        # 缓存短期空值
        await redis_util.set_cache(cache_key, "NULL", ex=60)  # 1分钟过期
        return None
```

### 调试技巧

#### 1. 开发环境调试

**启用详细日志：**
```python
# 临时增加调试日志
import logging
logging.basicConfig(level=logging.DEBUG)

# 或者使用loguru
from loguru import logger
logger.add("debug.log", level="DEBUG")
```

**使用断点调试：**
```python
# 在代码中添加断点
import pdb; pdb.set_trace()

# 或者使用ipdb（更友好的界面）
import ipdb; ipdb.set_trace()
```

#### 2. 生产环境调试

**远程调试工具：**
```bash
# 使用strace跟踪系统调用
sudo strace -p $(pgrep -f "gunicorn.*main:server")

# 使用lsof查看打开的文件
sudo lsof -p $(pgrep -f "gunicorn.*main:server")
```

**性能分析：**
```python
# 使用cProfile分析性能
python -m cProfile -o profile.out main.py

# 分析结果
python -c "import pstats; pstats.Stats('profile.out').sort_stats('cumtime').print_stats(20)"
```

### 监控告警

#### 1. 基础监控指标

**系统指标：**
- CPU使用率
- 内存使用率
- 磁盘空间
- 网络连接数

**应用指标：**
- 请求成功率
- 平均响应时间
- Redis缓存命中率
- Bing API调用频率

#### 2. 告警规则示例

```yaml
# prometheus alerts
groups:
  - name: bingwallpaper
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{job="bingwallpaper",code!~"2.."}[5m]) > 0.1
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "高错误率告警"
          description: "5分钟内错误率超过10%"

      - alert: HighResponseTime
        expr: histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m])) > 2
        for: 3m
        labels:
          severity: warning
        annotations:
          summary: "响应时间过长"
          description: "95%响应时间超过2秒"

      - alert: RedisDown
        expr: up{job="redis"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Redis服务宕机"
          description: "Redis服务不可达"
```

## 注意事项

### 安全考虑

#### 1. 网络安全
- **限制Redis访问**: 确保Redis只监听内网地址，不要暴露到公网
- **使用HTTPS**: 生产环境必须使用HTTPS协议
- **防火墙配置**: 只开放必要的端口（80, 443, 22）

#### 2. 应用安全
- **输入验证**: 所有API参数都要进行严格验证
- **错误信息**: 避免在错误响应中暴露内部信息
- **日志脱敏**: 确保日志中不包含敏感信息

#### 3. 依赖安全
```bash
# 定期检查依赖漏洞
uvx safety
safety check

# 更新依赖到安全版本
uv lock --upgrade-package package_name
```

### 性能优化建议

#### 1. 缓存策略优化
- **缓存预热**: 应用启动时预加载热点数据
- **缓存分层**: 考虑在Redis基础上添加本地缓存
- **缓存一致性**: 确保缓存更新策略的正确性

#### 2. 数据库优化
```python
# Redis连接池优化
redis_pool = redis.ConnectionPool(
    host='localhost',
    port=6379,
    max_connections=20,
    retry_on_timeout=True
)
```

#### 3. 异步优化
```python
# 使用异步HTTP客户端
import asyncio
import aiohttp

async def fetch_multiple_wallpapers():
    """并发获取多个壁纸"""
    async with aiohttp.ClientSession() as session:
        tasks = []
        for i in range(8):  # 获取最近8天的壁纸
            task = fetch_wallpaper_async(session, idx=i)
            tasks.append(task)

        results = await asyncio.gather(*tasks, return_exceptions=True)
        return [r for r in results if not isinstance(r, Exception)]
```

### 扩展性考虑

#### 1. 水平扩展
- **无状态设计**: 确保应用实例之间无状态依赖
- **负载均衡**: 使用Nginx或云负载均衡器分发请求
- **数据分片**: 大数据量时考虑Redis分片或集群

#### 2. 功能扩展
- **插件架构**: 设计可插拔的功能模块
- **配置驱动**: 通过配置文件控制功能开关
- **版本兼容**: API设计时考虑向后兼容性

### 维护最佳实践

#### 1. 代码维护
- **定期重构**: 定期审查和优化代码结构
- **文档更新**: 保持文档与代码同步
- **依赖管理**: 定期更新依赖并测试兼容性

#### 2. 运维维护
- **自动化部署**: 使用CI/CD流水线自动化部署
- **备份策略**: 定期备份重要数据和配置
- **监控告警**: 建立完善的监控告警体系

#### 3. 团队协作
- **代码审查**: 所有代码变更都要经过审查
- **知识分享**: 定期进行技术分享和培训
- **文档规范**: 建立清晰的开发文档规范

---

**最后更新**: 2026-08-02
**文档版本**: v1.1.0
**适用项目版本**: v0.0.5

如有任何问题，请查阅项目的[CLAUDE.md](./CLAUDE.md)文件或联系项目维护者。
