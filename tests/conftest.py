"""pytest 公共 fixture。"""

import pytest
from httpx import ASGITransport, AsyncClient

from main import server


@pytest.fixture
async def client():
    """FastAPI 测试客户端（ASGI 直连，不触发 lifespan，不连真实 Redis）。"""
    transport = ASGITransport(app=server)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
