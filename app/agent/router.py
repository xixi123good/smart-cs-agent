"""Router Agent：意图分类"""
from langchain_core.messages import SystemMessage, HumanMessage
from app.agent.llm import get_llm
from app.core.logging import get_logger

logger = get_logger("agent.router")

ROUTER_PROMPT = """你是意图分类器。根据用户消息判断意图类别。

类别:
- knowledge: 产品功能、使用方法、政策咨询（如"怎么退款""如何创建看板"）
- service: 需要执行操作（如"帮我查订单""创建工单""计算退款"）
- escalation: 用户明确要求转人工、投诉、或情绪激动
- chitchat: 闲聊、打招呼

只输出类别单词，不要解释。"""


async def classify_intent(message: str) -> str:
    llm = get_llm(temperature=0.0)
    resp = await llm.ainvoke([
        SystemMessage(content=ROUTER_PROMPT),
        HumanMessage(content=message),
    ])
    intent = resp.content.strip().lower()
    # 容错：如果LLM输出了多余内容，提取关键词
    for valid in ["knowledge", "service", "escalation", "chitchat"]:
        if valid in intent:
            logger.info("intent_classified", intent=valid)
            return valid
    logger.warning("intent_fallback", raw=intent)
    return "knowledge"  # 默认走知识问答