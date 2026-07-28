"""知识库管理 API"""
import json
import uuid
from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.core.security import get_current_user
from app.core.exceptions import success_response, NotFoundException
from app.models.user import User
from app.models.knowledge import KnowledgeDocument, KnowledgeChunk
from app.rag.ingest import ingest_document
from app.rag.embedder import embed_texts
from app.core.logging import get_logger

logger = get_logger("api.knowledge")
router = APIRouter(prefix="/api/knowledge", tags=["知识库"])


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """上传文档 → 解析 → 分块 → 向量化 → 入库"""
    # 1. 保存临时文件
    import tempfile, os
    suffix = os.path.splitext(file.filename)[1]
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    tmp.write(await file.read())
    tmp.close()

    try:
        # 2. 解析+分块
        chunks = await ingest_document(tmp.name, title)

        # 3. 向量化
        texts = [c["content"] for c in chunks]
        embeddings = embed_texts(texts)

        # 4. 创建文档记录
        doc = KnowledgeDocument(
            id=uuid.uuid4(),
            title=title,
            file_path=file.filename,
            file_type=suffix.lstrip("."),
            status="completed",
            chunk_count=len(chunks),
            uploaded_by=current_user.id,
        )
        db.add(doc)

        # 5. 创建分块记录
        for i, chunk in enumerate(chunks):
            db.add(KnowledgeChunk(
                id=uuid.uuid4(),
                document_id=doc.id,
                content=chunk["content"],
                chunk_index=chunk["chunk_index"],
                embedding=embeddings[i],
                metadata_json=json.dumps(chunk["metadata"], ensure_ascii=False),
            ))

        await db.commit()
        logger.info("doc_ingested", title=title, chunks=len(chunks))
        return success_response({"doc_id": str(doc.id), "chunk_count": len(chunks)})
    finally:
        os.unlink(tmp.name)


@router.get("/documents")
async def list_documents(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """查询知识库文档列表"""
    result = await db.execute(
        select(KnowledgeDocument).order_by(KnowledgeDocument.created_at.desc())
    )
    docs = result.scalars().all()
    return success_response([
        {"id": str(d.id), "title": d.title, "file_type": d.file_type,
         "status": d.status, "chunk_count": d.chunk_count,
         "created_at": d.created_at.isoformat()}
        for d in docs
    ])


@router.delete("/documents/{doc_id}")
async def delete_document(
    doc_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除文档及其所有分块"""
    result = await db.execute(
        select(KnowledgeDocument).where(KnowledgeDocument.id == uuid.UUID(doc_id))
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise NotFoundException("文档不存在")

    # 删除关联分块
    chunks_result = await db.execute(
        select(KnowledgeChunk).where(KnowledgeChunk.document_id == doc.id)
    )
    for chunk in chunks_result.scalars().all():
        await db.delete(chunk)
    await db.delete(doc)
    await db.commit()
    return success_response(message="已删除")