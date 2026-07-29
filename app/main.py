"""SmartCS-Agent 入口"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.middleware import RequestTracingMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.core.redis import init_redis, close_redis
    print(f"[SmartCS-Agent] 启动 | 环境: {settings.APP_ENV}")
    await init_redis()
    yield
    await close_redis()
    print("[SmartCS-Agent] 已关闭")


app = FastAPI(
    title=settings.APP_NAME,
    description="企业级智能客服 Agent - LangGraph + DeepSeek",
    version="0.1.0",
    lifespan=lifespan,
)

setup_logging(debug=settings.DEBUG)
app.add_middleware(RequestTracingMiddleware)

from app.core.exceptions import register_exception_handlers
register_exception_handlers(app)

from app.api.auth import router as auth_router
app.include_router(auth_router)

from app.api.knowledge import router as knowledge_router
app.include_router(knowledge_router)

from app.api.chat import router as chat_router
app.include_router(chat_router)

from app.api.admin import router as admin_router
app.include_router(admin_router)

from app.api.approval import router as approval_router
app.include_router(approval_router)


@app.get("/health", tags=["系统"])
async def health_check():
    return {"status": "healthy", "service": settings.APP_NAME}


@app.get("/", tags=["系统"])
async def root():
    return {"service": settings.APP_NAME, "version": "0.1.0", "docs": "/docs"}