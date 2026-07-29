"""Supervisor：统一调度"""
from app.observability.metrics import metrics
from app.agent.router import classify_intent
from app.agent.knowledge_agent import handle_knowledge
from app.agent.service_agent import handle_service
from app.agent.escalation import handle_escalation
from app.agent.self_check import check_output
from app.core.logging import get_logger

logger = get_logger("agent.supervisor")


async def process_message(user_message: str, user_id: str, conversation_id: str) -> dict:
    import time
    start = time.time()
    """处理一条用户消息的完整流程"""
    logger.info("processing", user_id=user_id, message=user_message[:50])

    # 1. 意图分类
    intent = await classify_intent(user_message)

    # 2. 分发到对应Agent
    if intent == "knowledge":
        answer = await handle_knowledge(user_message)
    elif intent == "service":
        answer = await handle_service(user_message)
    elif intent == "escalation":
        answer = await handle_escalation(user_message)
    else:  # chitchat
        answer = "你好！我是智云科技智能客服，有什么可以帮您的？您可以问我产品功能、退款政策，或者让我帮您查订单、建工单。"

    # 3. 输出自检（闲聊跳过）
    if intent != "chitchat":
        check = await check_output(user_message, answer)
        if not check["pass"]:
            logger.warning("self_check_failed", reason=check["reason"])
            # 不通过时加个提示，但不阻塞
            answer += "\n\n（提示：以上回答仅供参考，如需进一步帮助请联系人工客服）"

    logger.info("done", intent=intent, answer_len=len(answer))
    latency = int((time.time() - start) * 1000)
    metrics.record(intent=intent, latency_ms=latency)
    return {"answer": answer, "intent": intent, "conversation_id": conversation_id}