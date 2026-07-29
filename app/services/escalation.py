"""人工转接服务"""
from typing import Dict
from langchain_core.messages import SystemMessage, HumanMessage
from app.agent.llm import get_llm
from app.core.logging import get_logger

logger = get_logger("services.escalation")

# 记录每个用户的未解决轮次
_unresolved_counts: Dict[str, int] = {}

NEGATIVE_KEYWORDS = ["垃圾", "骗子", "太差了", "投诉你", "没用", "废物", "差评"]


def check_auto_escalation(user_id: str, message: str, resolved: bool) -> bool:
    """判断是否需要自动转人工"""
    # 条件1：用户情绪负面
    if any(kw in message for kw in NEGATIVE_KEYWORDS):
        logger.info("escalation_negative_emotion", user_id=user_id)
        return True

    # 条件2：连续2轮未解决
    if not resolved:
        _unresolved_counts[user_id] = _unresolved_counts.get(user_id, 0) + 1
        if _unresolved_counts[user_id] >= 2:
            logger.info("escalation_unresolved", user_id=user_id, count=_unresolved_counts[user_id])
            _unresolved_counts[user_id] = 0
            return True
    else:
        _unresolved_counts[user_id] = 0

    return False


async def generate_escalation_summary(message: str, history: str = "") -> str:
    """为人工客服生成转接摘要"""
    llm = get_llm(temperature=0.2)
    resp = await llm.ainvoke([
        SystemMessage(content="你是客服主管，为人工客服生成简洁的转接摘要。"),
        HumanMessage(content=f"用户消息: {message}\n历史: {history or '无'}\n\n请输出：\n【问题】一句话\n【情绪】正面/中性/负面\n【建议】处理方向"),
    ])
    return resp.content