"""
全局配置管理
使用 pydantic-settings 从 .env 文件和环境变量加载配置
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置类 - 所有配置项集中管理"""

    # 应用基础
    APP_NAME: str = "SmartCS-Agent"
    APP_ENV: str = "development"  # development / staging / production
    DEBUG: bool = True
    SECRET_KEY: str = "change-this-to-a-random-secret-key"

    # 数据库
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres123@localhost:5432/smart_cs"
    DATABASE_SYNC_URL: str = "postgresql://postgres:postgres123@localhost:5432/smart_cs"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # DeepSeek LLM
    DEEPSEEK_API_KEY: str = "your-deepseek-api-key-here"
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"
    LLM_MODEL_MAIN: str = "deepseek-chat"
    LLM_MODEL_FALLBACK: str = "deepseek-reasoner"

    # Langfuse 可观测性
    LANGFUSE_PUBLIC_KEY: str = ""
    LANGFUSE_SECRET_KEY: str = ""
    LANGFUSE_HOST: str = "http://localhost:3000"

    # JWT 认证
    JWT_SECRET_KEY: str = "change-this-jwt-secret"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # 限流
    RATE_LIMIT_PER_MINUTE: int = 10
    RATE_LIMIT_BURST: int = 20

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例（缓存，避免重复读取 .env）"""
    return Settings()


settings = get_settings()
