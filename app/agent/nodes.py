"""ReAct 四节点：plan → act → observe → reflect"""
from langchain_core.messages import AIMessage, SystemMessage
from app.agent.state import AgentState
from app.agent.llm import get_llm
from app.core.logging import get_logger

logger = get_logger("agent.nodes")

PLAN_PROMPT = """你是智云科技客服Agent。分析用户意图并制定行动计划。
用户消息: {message}

请判断意图类别(knowledge/service/chitchat/escalation)，并简述你的处理计划。
格式: 意图: xxx | 计划: xxx"""

REFLECT_PROMPT = """评估当前回答质量：
- 是否完整回答了用户问题？
- 是否需要补充信息？
回答"完成"或"继续"。"""


async def plan_node(state: AgentState) -> dict:
    """规划：分析意图，制定计划"""
    messages = state["messages"]
    last_msg = messages[-1].content if messages else ""
    llm = get_llm()
    resp = await llm.ainvoke([
        SystemMessage(content="你是一个任务规划器。"),
        AIMessage(content=""),
        SystemMessage(content=PLAN_PROMPT.format(message=last_msg)),
    ])
    logger.info("plan_done", response=resp.content[:100])
    return {"intent": resp.content}


async def act_node(state: AgentState) -> dict:
    """执行：根据计划生成回答"""
    llm = get_llm(temperature=0.3)
    messages = state["messages"]
    resp = await llm.ainvoke(messages)
    return {"messages": [resp]}


async def observe_node(state: AgentState) -> dict:
    """观察：收集执行结果"""
    tool_results = state.get("tool_results", [])
    logger.info("observe", tool_count=len(tool_results))
    return {}


async def reflect_node(state: AgentState) -> dict:
    """反思：判断是否需要继续"""
    retry = state.get("retry_count", 0)
    if retry >= 2:
        return {"is_complete": True, "retry_count": retry}
    return {"is_complete": True, "retry_count": retry}


def should_continue(state: AgentState) -> str:
    """条件边：决定下一步走向"""
    if state.get("needs_human"):
        return "human"
    if state.get("is_complete"):
        return "end"
    return "continue"