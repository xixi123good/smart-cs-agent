"""Langfuse 全链路追踪（手动上报）"""
from langfuse import Langfuse
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("observability")

langfuse = Langfuse(
    public_key=settings.LANGFUSE_PUBLIC_KEY,
    secret_key=settings.LANGFUSE_SECRET_KEY,
    host=settings.LANGFUSE_HOST,
)


async def traced_process(user_message: str, user_id: str = None, conversation_id: str = None):
    """带追踪的消息处理"""
    # 创建一条 trace
    trace = langfuse.trace(
        name="agent_process",
        user_id=user_id,
        session_id=conversation_id,
        input=user_message,
    )

    from app.agent.supervisor import process_message
    result = await process_message(
        user_message=user_message,
        user_id=user_id,
        conversation_id=conversation_id,
    )

    # 更新 trace 的输出
    trace.update(
        output=result["answer"],
        metadata={"intent": result["intent"]},
    )

    # 确保数据发送
    langfuse.flush()

    logger.info("trace_sent", trace_id=trace.id)
    return result