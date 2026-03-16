from aiocache import caches
from aiocache.base import BaseCache
from typing import cast

from toolbox.core.config import app_config

caches.set_config(
    {
        "default": {
            "cache": "aiocache.RedisCache",
            "endpoint": app_config.REDIS_HOST,
            "port": app_config.REDIS_PORT,
            "timeout": 1,
            "serializer": {"class": "aiocache.serializers.PickleSerializer"},
        }
    }
)
cache_provider = cast(BaseCache, caches.get("default"))
