"""文本向量化：BGE-M3"""
import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"  # 国内镜像

from typing import List
from sentence_transformers import SentenceTransformer
from app.core.logging import get_logger

logger = get_logger("rag.embedder")
_model = None


def get_embed_model():
    global _model
    if _model is None:
        logger.info("loading_model", model="BAAI/bge-m3")
        _model = SentenceTransformer("BAAI/bge-m3")
    return _model


def embed_texts(texts: List[str]) -> List[List[float]]:
    return get_embed_model().encode(texts, normalize_embeddings=True).tolist()


def embed_single(text: str) -> List[float]:
    return embed_texts([text])[0]