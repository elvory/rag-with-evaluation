"""向量检索。返回 top-k 命中的 chunk，包含元数据和相似度。"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.config import settings
from src.ingest import get_chroma, get_embedder


@dataclass
class RetrievedChunk:
    chunk_id: str
    doc_id: str
    text: str
    score: float   # 越大越相关（1 - cosine_distance）


def retrieve(query: str, top_k: int | None = None, collection_name: str = "fastapi_docs", chroma_dir: Path | None = None) -> list[RetrievedChunk]:
    k = top_k if top_k is not None else settings.top_k
    if k <= 0:
        raise ValueError("top_k 必须为正整数")
    coll = get_chroma(collection_name, chroma_dir=chroma_dir, create=False)
    count = coll.count()
    if not count:
        return []
    embedder = get_embedder()
    q_emb = embedder.encode([query], normalize_embeddings=True).tolist()

    res = coll.query(query_embeddings=q_emb, n_results=min(k, count))

    chunks: list[RetrievedChunk] = []
    for cid, doc, meta, dist in zip(
        res["ids"][0], res["documents"][0], res["metadatas"][0], res["distances"][0]
    ):
        chunks.append(RetrievedChunk(
            chunk_id=cid,
            doc_id=meta["doc_id"],
            text=doc,
            score=1.0 - dist,
        ))
    return chunks
