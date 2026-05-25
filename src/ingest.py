"""文档加载、切片、向量化、入库。

切片策略：按段落（空行分隔）打包到目标 chunk_size，再在相邻 chunk 间加固定字符 overlap。
切片粒度是评估里要 A/B 对比的关键变量，所以这里参数都从 settings 走。
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer

from src.config import settings


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str      # 源文档文件名
    text: str
    order: int       # 文档内顺序


def split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """按段落打包到 chunk_size，再加 overlap。"""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    buf: list[str] = []
    buf_len = 0

    def flush():
        if buf:
            chunks.append("\n\n".join(buf))

    for p in paragraphs:
        if buf_len + len(p) <= chunk_size or not buf:
            buf.append(p)
            buf_len += len(p) + 2
        else:
            flush()
            buf = [p]
            buf_len = len(p)
    flush()

    if overlap <= 0 or len(chunks) <= 1:
        return chunks

    overlapped = [chunks[0]]
    for i in range(1, len(chunks)):
        prev_tail = chunks[i - 1][-overlap:]
        overlapped.append(prev_tail + "\n\n" + chunks[i])
    return overlapped


def load_docs(docs_dir: Path) -> list[tuple[str, str]]:
    """返回 [(doc_id, text), ...]。"""
    out = []
    for p in sorted(docs_dir.glob("*.md")):
        out.append((p.name, p.read_text(encoding="utf-8")))
    return out


def make_chunks(chunk_size: int, overlap: int) -> list[Chunk]:
    result: list[Chunk] = []
    for doc_id, text in load_docs(settings.docs_dir):
        for i, chunk_text in enumerate(split_text(text, chunk_size, overlap)):
            cid = hashlib.md5(f"{doc_id}-{i}-{chunk_size}-{overlap}".encode()).hexdigest()[:12]
            result.append(Chunk(chunk_id=cid, doc_id=doc_id, text=chunk_text, order=i))
    return result


_embedder: SentenceTransformer | None = None


def get_embedder() -> SentenceTransformer:
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer(settings.embed_model)
    return _embedder


def get_chroma(collection_name: str = "fastapi_docs"):
    client = chromadb.PersistentClient(
        path=str(settings.chroma_dir),
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    return client.get_or_create_collection(collection_name, metadata={"hnsw:space": "cosine"})


def ingest(chunk_size: int | None = None, overlap: int | None = None, collection_name: str = "fastapi_docs") -> int:
    """执行入库。返回 chunk 数。chunk_size/overlap 可显式传入用于 A/B 评估。"""
    cs = chunk_size if chunk_size is not None else settings.chunk_size
    ov = overlap if overlap is not None else settings.chunk_overlap

    chunks = make_chunks(cs, ov)
    embedder = get_embedder()
    embeddings = embedder.encode([c.text for c in chunks], show_progress_bar=True, normalize_embeddings=True).tolist()

    coll = get_chroma(collection_name)
    # 重新入库：先清空
    existing = coll.get()
    if existing["ids"]:
        coll.delete(ids=existing["ids"])

    coll.add(
        ids=[c.chunk_id for c in chunks],
        embeddings=embeddings,
        documents=[c.text for c in chunks],
        metadatas=[{"doc_id": c.doc_id, "order": c.order} for c in chunks],
    )
    return len(chunks)
