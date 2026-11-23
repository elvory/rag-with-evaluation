"""端到端 RAG pipeline：retrieve -> 组装 prompt -> LLM 回答。"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from src.llm import chat
from src.retriever import RetrievedChunk, retrieve


SYSTEM_PROMPT = """你是一名 FastAPI 文档问答助手。请严格根据下方"参考资料"回答用户的问题。

要求：
1. 答案必须能从参考资料中推导得到，不要编造代码、配置或概念。
2. 如果参考资料不足以回答，直接说"根据提供资料无法回答"，不要硬猜。
3. 答案尽量简洁、直接，必要时附上简短代码片段。
4. 不要在回答中暴露"参考资料 1/2"这种内部编号。
"""


@dataclass
class RAGResult:
    question: str
    answer: str
    retrieved: list[RetrievedChunk] = field(default_factory=list)

    def cited_doc_ids(self) -> list[str]:
        seen = []
        for c in self.retrieved:
            if c.doc_id not in seen:
                seen.append(c.doc_id)
        return seen


def build_prompt(question: str, chunks: list[RetrievedChunk]) -> list[dict]:
    context_blocks = []
    for i, c in enumerate(chunks, 1):
        context_blocks.append(f"【参考资料 {i}】（来源：{c.doc_id}）\n{c.text}")
    context = "\n\n".join(context_blocks) if context_blocks else "（无）"

    user_content = f"参考资料：\n\n{context}\n\n---\n\n用户问题：{question}"
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]


def answer_from_chunks(question: str, chunks: list[RetrievedChunk]) -> RAGResult:
    messages = build_prompt(question, chunks)
    reply = chat(messages, temperature=0.2)
    return RAGResult(question=question, answer=reply, retrieved=chunks)


def answer(question: str, top_k: int | None = None, chroma_dir: Path | None = None) -> RAGResult:
    chunks = retrieve(question, top_k=top_k, chroma_dir=chroma_dir)
    return answer_from_chunks(question, chunks)
