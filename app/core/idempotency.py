"""幂等性保护：防止重复提交"""
from app.core.redis import get_redis
from app.core.logging import get_logger

logger = get_logger("core.idempotency")


async def check_idempotency(key: str, ttl: int = 300) -> bool:
    """
    检查请求是否重复。
    返回 True = 首次请求（放行），False = 重复请求（拦截）
    """
    redis = get_redis()
    if not redis:
        return True  # Redis不可用时放行

    idem_key = f"idempotent:{key}"
    exists = await redis.exists(idem_key)
    if exists:
        logger.warning("duplicate_request", key=key)
        return False
    await redis.set(idem_key, "1", ex=ttl)
    return True