"""
SmartCS-Agent: 企业级智能客服 Agent 系统
FastAPI 应用入口
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理：启动时初始化资源，关闭时释放资源"""
    # === 启动阶段 ===
    # TODO: 初始化数据库连接池
    # TODO: 初始化 Redis 连接
    # TODO: 初始化 Langfuse tracer
    print(f"[SmartCS-Agent] 启动完成 | 环境: {settings.APP_ENV}")
    yield
    # === 关闭阶段 ===
    # TODO: 关闭数据库连接池
    # TODO: 关闭 Redis 连接
    print("[SmartCS-Agent] 已优雅关闭")


app = FastAPI(
    title=settings.APP_NAME,
    description="企业级智能客服 Agent 系统 - 基于 LangGraph + DeepSeek",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health", tags=["系统"])
async def health_check():
    """健康检查端点 - 供 Docker/负载均衡器探活"""
    return {"status": "healthy", "service": settings.APP_NAME}


@app.get("/", tags=["系统"])
async def root():
    """根路径 - API 概览"""
    return {
        "service": settings.APP_NAME,
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health",
    }
