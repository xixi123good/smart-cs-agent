"""向量检索"""
from typing import List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.rag.embedder import embed_single


async def vector_search(query: str, db: AsyncSession, top_k: int = 5) -> List[Dict]:
    query_vec = embed_single(query)
    sql = text("""
        SELECT id, content, metadata_json,
               1 - (embedding <=> :vec) AS similarity
        FROM knowledge_chunks
        WHERE embedding IS NOT NULL
          AND 1 - (embedding <=> :vec) > 0.4
        ORDER BY embedding <=> :vec
        LIMIT :k
    """)
    result = await db.execute(sql, {"vec": str(query_vec), "k": top_k})
    return [
        {"id": str(r.id), "content": r.content,
         "metadata": r.metadata_json, "similarity": float(r.similarity)}
        for r in result.fetchall()
    ]


async def hybrid_search(query: str, db: AsyncSession, top_k: int = 5) -> List[Dict]:
    """混合检索（当前版本=纯向量，后续可扩展BM25）"""
    return await vector_search(query, db, top_k)