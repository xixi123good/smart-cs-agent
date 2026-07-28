"""LLM 调用封装"""
from langchain_openai import ChatOpenAI
from app.core.config import settings


def get_llm(temperature=0.1, model=None) -> ChatOpenAI:
    return ChatOpenAI(
        model=model or settings.LLM_MODEL_MAIN,
        openai_api_key=settings.DEEPSEEK_API_KEY,
        openai_api_base=settings.DEEPSEEK_BASE_URL,
        temperature=temperature,
        max_tokens=2000,
    )