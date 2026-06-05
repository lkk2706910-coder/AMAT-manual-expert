"""查詢向量庫，回傳最相關的手冊片段。

目前是「純檢索」：把最相關的段落找出來。
之後要加 AI 問答時，只要把這裡回傳的 chunks 餵給 LLM 當作 context 即可，
介面不用動。
"""
from src import config
from src.vectorstore import get_collection

# 模組層級快取 collection，避免每次查詢都重開
_collection = None


def _get():
    global _collection
    if _collection is None:
        _collection = get_collection()
    return _collection


def search(query: str, top_k: int = None):
    """語意檢索，回傳排序後的結果清單。

    每筆結果為 dict：
        {"text", "source", "chunk", "score"}
    score 為 0~1 的相似度（1 最相關），由 cosine 距離換算。
    """
    top_k = top_k or config.DEFAULT_TOP_K
    query = (query or "").strip()
    if not query:
        return []

    collection = _get()
    n = min(top_k, collection.count()) or 1

    results = collection.query(
        query_texts=[query],
        n_results=n,
        include=["documents", "metadatas", "distances"],
    )

    docs = results["documents"][0]
    metas = results["metadatas"][0]
    dists = results["distances"][0]

    out = []
    for doc, meta, dist in zip(docs, metas, dists):
        out.append({
            "text": doc,
            "source": meta.get("source", "?"),
            "chunk": meta.get("chunk"),
            # cosine 距離 → 相似度；clamp 到 0~1 避免浮點誤差
            "score": round(max(0.0, min(1.0, 1.0 - dist)), 4),
        })
    return out


def count() -> int:
    """目前向量庫裡有多少段。"""
    return _get().count()
