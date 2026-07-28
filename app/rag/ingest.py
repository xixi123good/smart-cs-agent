"""文档入库：解析→分块"""
import uuid
from pathlib import Path
from typing import List, Dict
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.core.logging import get_logger

logger = get_logger("rag.ingest")

def parse_document(file_path: str) -> str:
    path = Path(file_path)
    if path.suffix.lower() in (".txt", ".md"):
        return path.read_text(encoding="utf-8")
    elif path.suffix.lower() == ".pdf":
        from unstructured.partition.pdf import partition_pdf
        return "\n".join([str(el) for el in partition_pdf(filename=file_path)])
    raise ValueError(f"不支持: {path.suffix}")

def split_text(text: str, metadata: Dict = None) -> List[Dict]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=512, chunk_overlap=64,
        separators=["\n\n", "\n", "。", "！", "？", ".", " ", ""])
    return [{"id": str(uuid.uuid4()), "content": c, "chunk_index": i, "metadata": metadata or {}}
            for i, c in enumerate(splitter.split_text(text))]

async def ingest_document(file_path: str, title: str) -> List[Dict]:
    text = parse_document(file_path)
    logger.info("doc_parsed", file=file_path, length=len(text))
    return split_text(text, {"source": title, "file_path": file_path})