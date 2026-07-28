import time
from fastapi import HTTPException
from app.core.redis import get_redis
from app.core.config import settings

async def check_rate_limit(user_id: str):
    redis = get_redis()
    if not redis: return
    key = f"rate_limit:{user_id}"
    now = time.time()
    pipe = redis.pipeline()
    pipe.zremrangebyscore(key, 0, now - 60)
    pipe.zadd(key, {f"{now}": now})
    pipe.zcard(key)
    pipe.expire(key, 61)
    results = await pipe.execute()
    if results[2] > settings.RATE_LIMIT_PER_MINUTE:
        raise HTTPException(429, "请求过于频繁，每分钟最多10次")