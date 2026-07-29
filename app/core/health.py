"""健康检查 + 就绪检查"""
from fastapi import APIRouter
from app.core.redis import get_redis
from app.core.database import get_db, async_engine

router = APIRouter(tags=["系统"])


@router.get("/health")
async def health():
    """存活检查（K8s liveness probe）"""
    return {"status": "healthy"}


@router.get("/ready")
async def ready():
    """就绪检查（K8s readiness probe）：确认依赖服务可用"""
    checks = {}

    # 检查 Redis
    redis = get_redis()
    try:
        if redis:
            await redis.ping()
            checks["redis"] = "ok"
        else:
            checks["redis"] = "not_connected"
    except Exception:
        checks["redis"] = "error"

    # 检查数据库
    try:
        from sqlalchemy import text
        async with async_engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception:
        checks["database"] = "error"

    all_ok = all(v == "ok" for v in checks.values())
    return {"status": "ready" if all_ok else "degraded", "checks": checks}