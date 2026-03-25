from __future__ import annotations

import time

from fastapi import HTTPException
from redis.asyncio import Redis

from app.core.config import settings


class RateLimiter:
    def __init__(self, redis: Redis) -> None:
        self.redis = redis

    async def enforce(self, key: str) -> None:
        current_window = int(time.time() // 60)
        bucket = f"rate_limit:{key}:{current_window}"
        count = await self.redis.incr(bucket)
        if count == 1:
            await self.redis.expire(bucket, 70)
        if count > settings.rate_limit_per_minute:
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
