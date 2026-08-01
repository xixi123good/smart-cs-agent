"""Knowledge Agent：知识问答（真实 pgvector 检索版）"""
import json
from langchain_core.messages import SystemMessage, HumanMessage
from sqlalchemy import select
from app.agent.llm import get_llm
from app.rag.prompt import build_rag_prompt, NO_RESULT_FALLBACK
from app.rag.embedder import embed_single
from app.core.database import AsyncSessionLocal
from app.models.knowledge import KnowledgeChunk
from app.core.logging import get_logger

logger = get_logger("agent.knowledge")


async def vector_retrieve(query: str, top_k: int = 5) -> list:
    """pgvector 余弦相似度检索（ORM 版）"""
    query_embedding = embed_single(query)

    async with AsyncSessionLocal() as session:
        # 使用 pgvector ORM 的 cosine_distance 方法
        distance = KnowledgeChunk.embedding.cosine_distance(query_embedding)
        stmt = (
            select(KnowledgeChunk.content, KnowledgeChunk.metadata_json, distance.label("dist"))
            .where(KnowledgeChunk.embedding.isnot(None))
            .order_by(distance)
            .limit(top_k)
        )
        result = await session.execute(stmt)
        rows = result.fetchall()

    chunks = []
    for row in rows:
        content = row[0]
        dist = float(row[2]) if row[2] is not None else 1.0
        similarity = 1 - dist  # cosine_distance 返回的是距离，1-距离=相似度
        if similarity > 0.3:
            try:
                meta = json.loads(row[1]) if row[1] else {}
            except (json.JSONDecodeError, TypeError):
                meta = {}
            chunks.append({
                "content": content,
                "metadata": meta.get("source", "知识库"),
                "similarity": round(similarity, 3),
            })

    logger.info("vector_retrieve", query=query[:30], results=len(chunks))
    return chunks


async def handle_knowledge(message: str) -> str:
    # 1. 向量检索
    chunks = await vector_retrieve(message)
    if not chunks:
        return NO_RESULT_FALLBACK

    # 2. 构建 RAG Prompt
    system_prompt = build_rag_prompt(chunks)

    # 3. LLM 生成回答
    llm = get_llm(temperature=0.3)
    resp = await llm.ainvoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=message),
    ])
    logger.info("knowledge_answered", chunks_used=len(chunks))
    return resp.content