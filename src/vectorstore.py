"""封裝 ChromaDB：建立 client、collection，並掛上 bge-m3 embedding。

集中在這裡，讓 ingest（入庫）與 retriever（查詢）共用同一份設定，
避免兩邊參數對不上導致查不到。
"""
import chromadb
from chromadb.utils import embedding_functions

from src import config

# 模組層級快取，避免重複載入笨重的 embedding 模型
_embed_fn = None


def get_embedding_function():
    """取得（並快取）SentenceTransformer embedding 函式。"""
    global _embed_fn
    if _embed_fn is None:
        _embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=config.EMBED_MODEL
        )
    return _embed_fn


def get_collection():
    """開啟（或建立）持久化的 collection。"""
    client = chromadb.PersistentClient(path=str(config.DB_DIR))
    return client.get_or_create_collection(
        name=config.COLLECTION_NAME,
        embedding_function=get_embedding_function(),
        metadata={"hnsw:space": "cosine"},  # 用 cosine 距離，較適合語意檢索
    )
