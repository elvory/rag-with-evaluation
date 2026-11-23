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
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("需要 chunk_size > overlap >= 0")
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
            cid = hashlib.sha256(f"{doc_id}-{i}-{chunk_size}-{overlap}-{chunk_text}".encode()).hexdigest()[:24]
            result.append(Chunk(chunk_id=cid, doc_id=doc_id, text=chunk_text, order=i))
    return result


_embedder: SentenceTransformer | None = None
_embedder_config: tuple | None = None


def get_embedder() -> SentenceTransformer:
    global _embedder, _embedder_config
    config = (settings.embed_model, settings.embed_revision, settings.embed_device, settings.embed_local_files_only)
    if _embedder is None or _embedder_config != config:
        _embedder = SentenceTransformer(
            settings.embed_model, revision=settings.embed_revision or None,
            device=settings.embed_device, local_files_only=settings.embed_local_files_only,
        )
        _embedder_config = config
    return _embedder


def get_model_metadata() -> dict:
    embedder = get_embedder()
    model_config = embedder[0].auto_model.config
    return {
        "model_id": settings.embed_model,
        "revision": getattr(model_config, "_commit_hash", None) or settings.embed_revision,
        "device": str(embedder.device),
        "max_seq_length": embedder.max_seq_length,
        "embedding_dimension": embedder.get_sentence_embedding_dimension(),
        "query_instruction": "none",
        "normalized": True,
    }


def get_chroma(collection_name: str = "fastapi_docs", chroma_dir: Path | None = None, *, create: bool = True):
    index_path = chroma_dir if chroma_dir is not None else settings.chroma_dir
    if not create and not index_path.exists():
        raise FileNotFoundError(f"索引不存在，请先入库：{index_path}")
    client = chromadb.PersistentClient(
        path=str(index_path),
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    if create:
        return client.get_or_create_collection(collection_name, metadata={"hnsw:space": "cosine"})
    return client.get_collection(collection_name)


def ingest(chunk_size: int | None = None, overlap: int | None = None,
           collection_name: str = "fastapi_docs", chroma_dir: Path | None = None) -> int:
    """写入空集合。已有数据时拒绝覆盖，调用方可选择新的路径或集合。"""
    cs = chunk_size if chunk_size is not None else settings.chunk_size
    ov = overlap if overlap is not None else settings.chunk_overlap
    if cs <= 0 or not 0 <= ov < cs:
        raise ValueError("需要 chunk_size > overlap >= 0")
    coll = get_chroma(collection_name, chroma_dir=chroma_dir)
    if coll.count():
        raise FileExistsError("索引已存在，拒绝覆盖。请使用新的索引路径或集合。")
    chunks = make_chunks(cs, ov)
    if not chunks:
        raise ValueError(f"知识库没有非空 Markdown 文本：{settings.docs_dir}")
    embedder = get_embedder()
    embeddings = embedder.encode(
        [c.text for c in chunks], show_progress_bar=True, normalize_embeddings=True
    ).tolist()
    coll.add(
        ids=[c.chunk_id for c in chunks], embeddings=embeddings,
        documents=[c.text for c in chunks],
        metadatas=[{"doc_id": c.doc_id, "order": c.order} for c in chunks],
    )
    return len(chunks)
