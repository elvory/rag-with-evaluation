"""检索指标纯函数，支持证据级主指标和文档级诊断指标。"""
from __future__ import annotations


def evaluate_evidence(retrieved: list[dict], relevant_evidence: list[dict]) -> dict:
    """按原始切片顺序计算证据召回、首命中倒数排名和任一证据命中。

    每项必要证据可有多个等价引文。引文完整出现在同源切片中即命中，
    比较时仅归一化空白。无金标证据的题返回 None。
    """
    if not relevant_evidence:
        return {"recall": None, "rr": None, "hit": None, "matched_evidence_ids": []}

    chunks = [(chunk["doc_id"], " ".join(chunk["text"].split())) for chunk in retrieved]
    matched_ranks: list[int] = []
    matched_ids: list[str] = []
    for unit in relevant_evidence:
        alternatives = [
            (item["doc_id"], " ".join(item["quote"].split()))
            for item in unit["alternatives"]
        ]
        for rank, (doc_id, text) in enumerate(chunks, 1):
            if any(source == doc_id and quote and quote in text for source, quote in alternatives):
                matched_ranks.append(rank)
                matched_ids.append(unit["id"])
                break

    first_rank = min(matched_ranks, default=0)
    return {
        "recall": len(matched_ids) / len(relevant_evidence),
        "rr": 1 / first_rank if first_rank else 0.0,
        "hit": float(bool(matched_ids)),
        "matched_evidence_ids": matched_ids,
    }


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


def hit_at_k(retrieved_doc_ids: list[str], relevant_doc_ids: list[str]) -> float:
    if not relevant_doc_ids:
        return float("nan")
    return float(bool(set(retrieved_doc_ids).intersection(relevant_doc_ids)))


def mean(values: list[float]) -> float:
    real = [v for v in values if v == v]  # 过滤 NaN
    return sum(real) / len(real) if real else 0.0
