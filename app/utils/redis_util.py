'''
Author: matiastang
Date: 2024-03-28 18:32:00
LastEditors: matiastang
LastEditTime: 2024-04-23 17:02:25
FilePath: /bingwallpaper/app/utils/redis_util.py
Description: Redis工具函数
'''

import json

from loguru import logger

from app.config import appSettings

# 使用全局单例更方便
# * 不用通过传递request: Request，再通过request.app.redis来获取app实例了
# * 不用通过延迟导入from main import server来引入定义在main中的app实例了
from app.server.app_server import get_app_server
from app.types.redis_types import RedisValue

REDIS_KEY_PREFIX = appSettings.redis_key_prefix
server = get_app_server()


async def set_cache(key: str, value: RedisValue, ex: int | None = None) -> bool | None:
    """缓存到redis

    Args:
        key (str): 缓存key
        value (RedisValue): 缓存value
        ex (int | None, optional): 缓存时间（秒）. Defaults to None.

    Returns:
        bool | None: 是否成功
    """

    if not all((key, value)):
        return False

    redis = server.redis
    assert redis is not None

    params = {
        'name': REDIS_KEY_PREFIX + key,
        'value': value,
    }
    if ex:
        params['ex'] = ex

    if isinstance(value, int | float | str):
        return await redis.set(**params)
    else:
        try:
            params['value'] = json.dumps(value)
            return await redis.set(**params)
        except json.JSONDecodeError:
            logger.warning(f'缓存Redis失败，key: {key} value: {value}')
            return False


async def get_cache(key: str) -> str | None:
    """获取redis缓存

    Args:
        key (str): 缓存key

    Returns:
        str | None: 缓存值（key 不存在时为 None）
    """
    redis = server.redis
    assert redis is not None
    return await redis.get(REDIS_KEY_PREFIX + key)


async def del_cache(key: str) -> int:
    """删除redis缓存

    Args:
        key (str): 缓存key

    Returns:
        int: 被删除的键数量
    """
    redis = server.redis
    assert redis is not None
    return await redis.delete(REDIS_KEY_PREFIX + key)
