"""Escalation Agent：人工转接"""
from langchain_core.messages import SystemMessage, HumanMessage
from app.agent.llm import get_llm
from app.core.logging import get_logger

logger = get_logger("agent.escalation")

SUMMARY_PROMPT = """请为人工客服生成对话摘要，格式：
【用户问题】一句话概括
【关键信息】列出重要细节
【建议处理方向】给人工客服的建议

用户消息: {message}"""


async def handle_escalation(message: str) -> str:
    # 生成摘要给人工客服
    llm = get_llm(temperature=0.2)
    resp = await llm.ainvoke([
        SystemMessage(content="你是客服主管，负责生成转接摘要。"),
        HumanMessage(content=SUMMARY_PROMPT.format(message=message)),
    ])
    logger.info("escalation_triggered")
    return (
        f"已为您转接人工客服，请稍候。\n\n"
        f"--- 以下是为人工客服准备的摘要 ---\n{resp.content}\n\n"
        f"人工客服工作时间：工作日 9:00-18:00\n"
        f"紧急问题请拨打：400-888-9999"
    )