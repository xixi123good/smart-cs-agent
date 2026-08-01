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
    # 预加载 BGE-M3 嵌入模型（避免首次请求超时）
    print("[Embedding] 预加载 BGE-M3 模型...")
    from app.rag.embedder import get_embed_model
    get_embed_model()
    print("[Embedding] 模型就绪 ✓")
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

from app.core.health import router as health_router
app.include_router(health_router)

from app.rag.embedder import get_embed_model
get_embed_model()


@app.get("/", tags=["系统"])
async def root():
    return {"service": settings.APP_NAME, "version": "0.1.0", "docs": "/docs"}