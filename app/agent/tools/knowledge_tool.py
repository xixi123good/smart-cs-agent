"""知识库搜索工具"""
from app.agent.tools.registry import registry


async def knowledge_search(query: str, **kwargs) -> dict:
    """搜索知识库，返回相关内容"""
    # 这里暂时用模拟数据，步骤5.1会接入真实RAG
    mock_results = [
        {"content": "智云平台支持7天无理由退款", "source": "退款政策"},
        {"content": "项目看板可在左侧导航栏创建", "source": "产品FAQ"},
    ]
    # 简单关键词匹配模拟
    matched = [r for r in mock_results if any(k in r["content"] for k in query)]
    return {"query": query, "results": matched or mock_results[:1]}


registry.register(
    name="knowledge_search",
    description="搜索产品知识库，回答用户关于产品功能、政策的问题",
    func=knowledge_search,
)