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
        answer = await handle_service(user_message, user_id=user_id)
    elif intent == "escalation":
        answer = await handle_escalation(user_message)
    else:  # chitchat
        from app.agent.llm import get_llm
        llm = get_llm()
        chitchat_prompt = (
            "你是智云科技的智能客服助手，只负责智云协作平台相关的客户服务。\n"
            "规则：\n"
            "1. 如果用户打招呼、表示感谢、说再见等社交寒暄，给出简短友好的回应（1-2句话）。\n"
            "2. 如果用户问了与智云科技产品/服务无关的问题（如养宠物、做饭、天气、娱乐等），"
            "请礼貌拒绝并引导回业务，例如：'这个问题超出了我的服务范围哦~ 我是智云科技的客服助手，"
            "可以帮您解答产品使用、订单查询、退款政策等问题，有什么需要吗？'\n"
            "3. 绝对不要回答与智云科技业务无关的知识性问题。\n"
            "4. 回复简短自然，不超过3句话。\n\n"
            f"用户说：{user_message}"
        )
        resp = await llm.ainvoke(chitchat_prompt)
        answer = resp.content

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