"""用户长期记忆：提取事实 + 召回"""
from typing import List
from langchain_core.messages import SystemMessage, HumanMessage
from app.agent.llm import get_llm
from app.core.logging import get_logger

logger = get_logger("agent.memory")

EXTRACT_PROMPT = """从以下对话中提取关于用户的关键事实（偏好、身份、历史问题等）。
每条事实一行，不超过20字。如果没有值得记录的信息，输出"无"。

对话:
{conversation}"""

# 内存存储（生产环境应存Redis/数据库）
_user_memories: dict[str, List[str]] = {}


async def extract_facts(user_id: str, conversation: str):
    """对话结束后，LLM提取用户事实并存储"""
    llm = get_llm(temperature=0.0)
    resp = await llm.ainvoke([
        SystemMessage(content="你是信息提取器，只输出事实列表。"),
        HumanMessage(content=EXTRACT_PROMPT.format(conversation=conversation)),
    ])
    content = resp.content.strip()
    if content == "无" or not content:
        return

    facts = [line.strip().lstrip("-•· ") for line in content.split("\n") if line.strip()]
    if user_id not in _user_memories:
        _user_memories[user_id] = []
    _user_memories[user_id].extend(facts)
    # 最多保留20条记忆
    _user_memories[user_id] = _user_memories[user_id][-20:]
    logger.info("memory_saved", user_id=user_id, facts=len(facts))


def recall_memory(user_id: str) -> str:
    """新会话开始时，召回用户记忆"""
    facts = _user_memories.get(user_id, [])
    if not facts:
        return ""
    return "该用户的历史信息：\n" + "\n".join(f"- {f}" for f in facts)