"""检索侧指标：纯函数，不依赖 LLM，便于单元测试。

只看 doc_id 层面的命中（一篇 md 是一个 doc），不细到 chunk。这样金标集只需标"应该来自哪几篇文档"。
对于无法从文档回答的 out_of_scope 题，relevant_docs 应为空——此时检索指标视为 N/A 不计入。
"""
from __future__ import annotations


def recall_at_k(retrieved_doc_ids: list[str], relevant_doc_ids: list[str]) -> float:
    if not relevant_doc_ids:
        return float("nan")
    retrieved_set = set(retrieved_doc_ids)
    hits = sum(1 for d in relevant_doc_ids if d in retrieved_set)
    return hits / len(relevant_doc_ids)


def precision_at_k(retrieved_doc_ids: list[str], relevant_doc_ids: list[str]) -> float:
    if not retrieved_doc_ids:
        return 0.0
    if not relevant_doc_ids:
        return float("nan")
    relevant_set = set(relevant_doc_ids)
    hits = sum(1 for d in retrieved_doc_ids if d in relevant_set)
    return hits / len(retrieved_doc_ids)


def reciprocal_rank(retrieved_doc_ids: list[str], relevant_doc_ids: list[str]) -> float:
    if not relevant_doc_ids:
        return float("nan")
    relevant_set = set(relevant_doc_ids)
    for i, d in enumerate(retrieved_doc_ids, 1):
        if d in relevant_set:
            return 1.0 / i
    return 0.0


def mean(values: list[float]) -> float:
    real = [v for v in values if v == v]  # 过滤 NaN
    return sum(real) / len(real) if real else 0.0
