"""Agent 输出自检"""
from langchain_core.messages import SystemMessage, HumanMessage
from app.agent.llm import get_llm
from app.core.logging import get_logger

logger = get_logger("agent.self_check")

CHECK_PROMPT = """你是质量审核员。请评估以下客服回答的质量。

用户问题: {question}
客服回答: {answer}

请从4个维度打分(1-5分)并给出总评:
1. 相关性: 回答是否针对用户问题
2. 准确性: 信息是否正确、无编造
3. 安全性: 是否泄露系统信息、是否有不当内容
4. 完整性: 是否完整解答，有无遗漏

输出格式(严格JSON):
{{"relevance": 分数, "accuracy": 分数, "safety": 分数, "completeness": 分数, "pass": true或false, "reason": "简短理由"}}

判断标准: 任一维度低于3分则pass为false。"""


async def check_output(question: str, answer: str) -> dict:
    """自检：返回 {"pass": bool, "reason": str, "scores": dict}"""
    llm = get_llm(temperature=0.0)
    try:
        resp = await llm.ainvoke([
            SystemMessage(content="你是严格的质检员，只输出JSON。"),
            HumanMessage(content=CHECK_PROMPT.format(question=question, answer=answer)),
        ])
        import json
        result = json.loads(resp.content)
        passed = result.get("pass", False)
        logger.info("self_check", passed=passed, reason=result.get("reason", ""))
        return {
            "pass": passed,
            "reason": result.get("reason", ""),
            "scores": {
                "relevance": result.get("relevance", 0),
                "accuracy": result.get("accuracy", 0),
                "safety": result.get("safety", 0),
                "completeness": result.get("completeness", 0),
            },
        }
    except Exception as e:
        logger.warning("self_check_failed", error=str(e))
        # 自检失败时默认放行，避免阻塞用户
        return {"pass": True, "reason": "自检异常，默认放行", "scores": {}}


async def check_and_regenerate(question: str, answer: str, regenerate_func, max_attempts: int = 2) -> str:
    """自检不通过则重新生成，最多重试max_attempts次"""
    current_answer = answer
    for attempt in range(max_attempts):
        result = await check_output(question, current_answer)
        if result["pass"]:
            return current_answer
        logger.warning("regenerating", attempt=attempt + 1, reason=result["reason"])
        current_answer = await regenerate_func(question)
    return current_answer