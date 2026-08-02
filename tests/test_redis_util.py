"""redis_util 单元测试（fakeredis）。"""

import json

import fakeredis.aioredis
import pytest

from app.utils import redis_util


@pytest.fixture
async def fake_redis(monkeypatch):
    """用 fakeredis 替换全局单例的 redis 连接。"""
    redis = fakeredis.aioredis.FakeRedis(decode_responses=True, encoding="utf8")
    monkeypatch.setattr(redis_util.server, "redis", redis)
    yield redis


async def test_set_and_get_string(fake_redis):
    assert await redis_util.set_cache("k1", "v1") in (True, None)
    assert await redis_util.get_cache("k1") == "v1"


async def test_set_json_value(fake_redis):
    assert await redis_util.set_cache("k2", {"a": 1, "b": [1, 2]}) in (True, None)
    val = await redis_util.get_cache("k2")
    assert json.loads(val) == {"a": 1, "b": [1, 2]}


async def test_set_with_expiry(fake_redis):
    assert await redis_util.set_cache("k3", "v3", ex=10) in (True, None)
    assert await redis_util.get_cache("k3") == "v3"
    ttl = await fake_redis.ttl(redis_util.REDIS_KEY_PREFIX + "k3")
    assert ttl > 0


async def test_empty_key_short_circuits(fake_redis):
    assert await redis_util.set_cache("", "v") is False


async def test_empty_value_short_circuits(fake_redis):
    assert await redis_util.set_cache("k", "") is False


async def test_del_cache(fake_redis):
    await redis_util.set_cache("k4", "v4")
    assert await redis_util.del_cache("k4") == 1
    assert await redis_util.get_cache("k4") is None


async def test_del_nonexistent_returns_zero(fake_redis):
    assert await redis_util.del_cache("nope") == 0


async def test_key_prefix_applied(fake_redis):
    await redis_util.set_cache("k5", "v5")
    assert await fake_redis.get(redis_util.REDIS_KEY_PREFIX + "k5") == "v5"
    # 不带前缀的 key 不应存在
    assert await fake_redis.get("k5") is None
