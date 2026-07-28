"""Knowledge Agent：知识问答"""
from langchain_core.messages import SystemMessage, HumanMessage
from app.agent.llm import get_llm
from app.rag.prompt import build_rag_prompt, NO_RESULT_FALLBACK
from app.core.logging import get_logger

logger = get_logger("agent.knowledge")

# 模拟检索结果（后续接入真实pgvector检索）
MOCK_KNOWLEDGE = [
    {"content": "登录智云平台后，点击左侧导航栏'项目管理'→'新建看板'即可创建项目看板。", "metadata": "产品FAQ"},
    {"content": "智云平台支持7天无理由退款，30天内扣除20%手续费。", "metadata": "退款政策"},
    {"content": "数据导出支持Excel、CSV、PDF三种格式，在报表页面点击右上角'导出'按钮。", "metadata": "产品FAQ"},
    {"content": "忘记密码可点击登录页'忘记密码'，通过注册邮箱重置。", "metadata": "产品FAQ"},
    {"content": "团队邀请：进入'设置'→'成员管理'→'邀请成员'，输入对方邮箱即可。", "metadata": "产品FAQ"},
]


def simple_retrieve(query: str, top_k: int = 3) -> list:
    """简单关键词匹配检索（模拟向量检索）"""
    scored = []
    for doc in MOCK_KNOWLEDGE:
        score = sum(1 for char in query if char in doc["content"])
        scored.append((score, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [doc for _, doc in scored[:top_k] if _ > 0] or MOCK_KNOWLEDGE[:1]


async def handle_knowledge(message: str) -> str:
    # 1. 检索相关内容
    chunks = simple_retrieve(message)
    if not chunks:
        return NO_RESULT_FALLBACK

    # 2. 构建RAG Prompt
    system_prompt = build_rag_prompt(chunks)

    # 3. LLM生成回答
    llm = get_llm(temperature=0.3)
    resp = await llm.ainvoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=message),
    ])
    logger.info("knowledge_answered", chunks_used=len(chunks))
    return resp.content