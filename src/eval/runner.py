"""Run an isolated RAG experiment and preserve its ranked evidence."""

from __future__ import annotations

import hashlib
import json
import math
import platform
import subprocess
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from statistics import fmean, median
from typing import Literal
from uuid import uuid4

from src.eval.metrics import (
    evaluate_evidence,
    hit_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)


CONTEXT_DEFINITION = (
    "Join retrieved chunk texts in raw rank order with two newlines. "
    "Character count is Python len. Tokens use the pinned BGE tokenizer "
    "without special tokens, padding or truncation. Prompt headers and query are excluded."
)


@dataclass(frozen=True)
class ExperimentConfig:
    name: str
    chunk_size: int
    chunk_overlap: int
    top_k: int

    def __post_init__(self) -> None:
        if self.chunk_size <= 0 or not 0 <= self.chunk_overlap < self.chunk_size:
            raise ValueError("chunk_size 必须大于 0，overlap 必须非负且小于 chunk_size")
        if self.top_k <= 0:
            raise ValueError("top_k 必须大于 0")


@dataclass
class ExperimentReport:
    run_id: str
    config: dict
    mode: str
    timestamp: str
    duration_sec: float
    metadata: dict
    n_chunks: int
    n_questions: int
    n_in_scope: int
    n_out_of_scope: int
    status_counts: dict
    metric_sample_counts: dict
    recall_mean: float | None
    precision_mean: float | None
    mrr: float | None
    hit_rate: float | None
    evidence_recall_mean: float | None
    evidence_mrr: float | None
    evidence_hit_rate: float | None
    accuracy_mean: float | None
    faithfulness_mean: float | None
    completeness_mean: float | None
    judge_avg_mean: float | None
    out_of_scope: dict
    per_question: list[dict]
    bad_cases: list[dict]
    schema_version: int = 1
    retrieved_context: dict | None = None

    @property
    def has_errors(self) -> bool:
        return any(counts["error"] for counts in self.status_counts.values())


def load_golden(path: Path) -> list[dict]:
    rows = []
    ids = set()
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path.name}:{line_no} 金标行不是合法 JSON") from exc
        if not isinstance(row, dict) or any(
            not isinstance(row.get(key), str) or not row[key].strip()
            for key in ("id", "question", "reference_answer")
        ):
            raise ValueError(f"{path.name}:{line_no} 缺少有效的 id、question 或 reference_answer")
        if row["id"] in ids:
            raise ValueError(f"{path.name}:{line_no} id 重复 {row['id']}")
        docs = row.get("relevant_docs")
        if not isinstance(docs, list) or not all(isinstance(doc, str) and doc for doc in docs):
            raise ValueError(f"{path.name}:{line_no} relevant_docs 必须为文件名列表")
        is_oos = row.get("category") == "out_of_scope"
        if bool(docs) == is_oos or (is_oos and row.get("relevant_evidence")):
            raise ValueError(f"{path.name}:{line_no} 范围外题不应有证据，范围内题需标注文档")
        ids.add(row["id"])
        rows.append(row)
    if not rows:
        raise ValueError(f"{path.name} 没有可评估的问题")
    return rows


def _sha256(contents: bytes) -> str:
    return hashlib.sha256(contents).hexdigest()


def _git_value(root: Path, *args: str) -> str | None:
    try:
        return subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True, text=True, encoding="utf-8", check=True, timeout=5,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return None


def _version(package: str) -> str | None:
    try:
        return version(package)
    except PackageNotFoundError:
        return None


def _validate_corpus(rows: list[dict], docs: dict[str, bytes]) -> None:
    normalized = {name: " ".join(contents.decode("utf-8").split()) for name, contents in docs.items()}
    for row in rows:
        doc_ids = set(row["relevant_docs"])
        if unknown_docs := doc_ids - docs.keys():
            raise ValueError(f"{row['id']} 金标引用了不存在的语料文件 {sorted(unknown_docs)}")
        units = row.get("relevant_evidence", [])
        if not isinstance(units, list):
            raise ValueError(f"{row['id']} relevant_evidence 必须为列表")
        seen_ids = set()
        for unit in units:
            unit_id = unit.get("id") if isinstance(unit, dict) else None
            if not isinstance(unit_id, str) or not unit_id.strip() or unit_id in seen_ids:
                raise ValueError(f"{row['id']} 证据单元缺少唯一 id")
            seen_ids.add(unit_id)
            alternatives = unit.get("alternatives")
            if not isinstance(alternatives, list) or not alternatives:
                raise ValueError(f"{unit_id} 至少需要一个证据引文")
            for alternative in alternatives:
                source = alternative.get("doc_id") if isinstance(alternative, dict) else None
                if not isinstance(source, str) or source not in doc_ids:
                    raise ValueError(f"{unit_id} 引文来源必须包含在本题的 relevant_docs")
                quote = alternative.get("quote")
                if not isinstance(quote, str) or not quote.strip() or (
                    " ".join(quote.split()) not in normalized[source]
                ):
                    raise ValueError(f"{unit_id} 的引文在 {source} 中不存在或为空 {quote!r}")


def _read_corpus(docs_dir: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in sorted(docs_dir.glob("*.md"))}


def capture_run_metadata(eval_file: Path) -> dict:
    """Capture the inputs and implementation used to compare separate runs."""
    from src.config import settings

    return _run_metadata(settings, eval_file, _read_corpus(settings.docs_dir))


def _run_metadata(settings, eval_file: Path, docs: dict[str, bytes]) -> dict:
    root = settings.project_root
    sources = sorted([*root.glob("src/**/*.py"), *root.glob("scripts/*.py"), *root.glob("requirements*.txt")])
    source_hashes = {path.relative_to(root).as_posix(): _sha256(path.read_bytes()) for path in sources}
    corpus_hashes = {name: _sha256(contents) for name, contents in docs.items()}
    git_status = _git_value(root, "status", "--porcelain", "--untracked-files=normal")
    return {
        "git": {
            "head": _git_value(root, "rev-parse", "HEAD"),
            "dirty": bool(git_status) if git_status is not None else None,
            "source_sha256": _sha256(json.dumps(source_hashes, sort_keys=True).encode("utf-8")),
            "source_files": source_hashes,
        },
        "inputs": {
            "dataset": {"name": eval_file.name, "sha256": _sha256(eval_file.read_bytes())},
            "corpus": corpus_hashes,
            "corpus_sha256": _sha256(json.dumps(corpus_hashes, sort_keys=True).encode("utf-8")),
        },
        "runtime": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "packages": {package: _version(package) for package in (
                "chromadb", "sentence-transformers", "transformers", "huggingface-hub",
                "torch", "numpy", "openai", "pydantic-settings",
            )},
        },
        "embedding_configuration": {
            "model_id": settings.embed_model, "revision": settings.embed_revision,
            "device": settings.embed_device, "local_files_only": settings.embed_local_files_only,
            "distance": "cosine", "query_instruction": "none", "normalized": True,
        },
        "metric_definitions": {
            "doc_rank": "Use top-k raw chunks for rank and unique document IDs for set-based metrics.",
            "doc_precision": "Relevant unique retrieved documents divided by unique retrieved documents.",
            "doc_recall": "Relevant unique retrieved documents divided by labeled relevant documents.",
            "doc_rr": "Reciprocal raw chunk rank of the first chunk from a relevant document.",
            "evidence_recall": "Covered required units divided by labeled required units; a unit is covered if a full alternative quote matches a ranked chunk from its labeled document, after normalization.",
            "evidence_rr": "Reciprocal raw chunk rank of the first matched evidence unit.",
            "hit": "1 if at least one relevant document or evidence unit is found in its respective ranking, else 0.",
            "aggregation": "Macro average over eligible successfully evaluated in-scope questions. Missing values are null.",
        },
    }


def _score_question(item: dict, chunks: list | None) -> dict:
    is_oos = item.get("category") == "out_of_scope"
    relevant_docs = list(dict.fromkeys(item["relevant_docs"]))
    relevant_evidence = item.get("relevant_evidence", [])
    ranked = [
        {"rank": rank, "chunk_id": chunk.chunk_id, "doc_id": chunk.doc_id,
         "text": chunk.text, "score": chunk.score}
        for rank, chunk in enumerate(chunks or [], 1)
    ]
    ranked_doc_ids = [chunk["doc_id"] for chunk in ranked]
    docs = list(dict.fromkeys(ranked_doc_ids))
    score = not is_oos and chunks is not None
    return {
        "qid": item["id"],
        "question": item["question"],
        "gold_answer": item["reference_answer"],
        "gold_note": item.get("gold_note"),
        "candidate_answer": None,
        "category": item.get("category", ""),
        "difficulty": item.get("difficulty", ""),
        "question_type": item.get("question_type"),
        "review_status": item.get("review_status"),
        "relevant_docs": relevant_docs,
        "relevant_evidence": relevant_evidence,
        "evidence_status": item.get("evidence_status", "unlabeled"),
        "retrieved_docs": docs,
        "retrieved_chunks": ranked,
        "recall": recall_at_k(docs, relevant_docs) if score else None,
        "precision": precision_at_k(docs, relevant_docs) if score else None,
        "rr": reciprocal_rank(ranked_doc_ids, relevant_docs) if score else None,
        "hit": hit_at_k(docs, relevant_docs) if score else None,
        "evidence": evaluate_evidence(ranked, relevant_evidence if score else []),
        "retrieval": {"status": "ok" if chunks is not None else "error"},
        "generation": {"status": "skipped"},
        "judge": {"status": "skipped", "accuracy": None, "faithfulness": None,
                  "completeness": None, "avg": None, "reason": None},
        "explicit_refusal": None,
    }


def _generate(row: dict, chunks: list, *, use_judge: bool) -> None:
    from src.rag import answer_from_chunks

    try:
        row["candidate_answer"] = answer_from_chunks(row["question"], chunks).answer
    except Exception as exc:
        row["generation"] = {"status": "error", "error_type": type(exc).__name__}
        return
    row["generation"] = {"status": "ok"}
    if row["category"] == "out_of_scope":
        row["explicit_refusal"] = row["candidate_answer"].strip().rstrip("。.!！") == "根据提供资料无法回答"
    if not use_judge:
        return

    from src.eval.judge import judge

    try:
        context = "\n\n".join(c.text for c in chunks)
        score = judge(row["question"], row["gold_answer"], row["candidate_answer"], context)
    except Exception as exc:
        row["judge"].update(status="error", error_type=type(exc).__name__)
    else:
        row["judge"].update(asdict(score), avg=score.avg, status="ok")


def _bad_case_reasons(row: dict) -> list[str]:
    reasons = []
    if row["recall"] is not None and row["recall"] < 1:
        reasons.append("document_miss")
    elif row["evidence"]["recall"] is not None and row["evidence"]["recall"] < 1:
        reasons.append("evidence_miss")
    if row["judge"]["avg"] is not None and row["judge"]["avg"] < 3:
        reasons.append("low_judge_score")
    if row["explicit_refusal"] is False:
        reasons.append("missing_explicit_refusal")
    return reasons


def _mean(values) -> float | None:
    scores = [value for value in values if value is not None]
    return sum(scores) / len(scores) if scores else None


def attach_context_sizes(report: ExperimentReport, tokenizer) -> dict | None:
    """Annotate successful queries with context size using raw ranked chunk text."""
    rows = [row for row in report.per_question if row["retrieval"]["status"] == "ok"]
    if not rows:
        return None
    texts = ["\n\n".join(chunk["text"] for chunk in row["retrieved_chunks"]) for row in rows]
    token_ids = tokenizer(
        texts, add_special_tokens=False, padding=False, truncation=False, verbose=False,
    )["input_ids"]
    for row, text, ids in zip(rows, texts, token_ids, strict=True):
        row["retrieved_context"] = {"chars": len(text), "bge_tokens": len(ids)}
    return {
        key: _describe_context_sizes([row["retrieved_context"][key] for row in rows])
        for key in ("chars", "bge_tokens")
    }


def _describe_context_sizes(values: list[int]) -> dict:
    sorted_values = sorted(values)
    return {
        "mean": fmean(values), "median": median(values),
        "p95_nearest_rank": sorted_values[math.ceil(0.95 * len(values)) - 1],
        "max": sorted_values[-1],
    }


def run_experiment(
    cfg: ExperimentConfig,
    use_judge: bool = False,
    *,
    mode: Literal["retrieval", "generation"] = "retrieval",
    eval_file: Path | None = None,
    reports_dir: Path | None = None,
    include_context_sizes: bool = False,
) -> ExperimentReport:
    from src.config import settings
    from src.ingest import get_model_metadata, ingest
    from src.retriever import retrieve

    if mode not in {"retrieval", "generation"}:
        raise ValueError(f"未知评估模式 {mode!r}")

    started_at = datetime.now(timezone.utc)
    start = time.perf_counter()
    eval_file = eval_file if eval_file is not None else settings.eval_file
    reports_dir = reports_dir if reports_dir is not None else settings.reports_dir
    golden = load_golden(eval_file)
    run_id = f"{started_at:%Y%m%dT%H%M%SZ}-{uuid4().hex[:12]}"
    run_dir = reports_dir / run_id
    chroma_dir = settings.eval_indexes_dir / run_id
    docs = _read_corpus(settings.docs_dir)
    _validate_corpus(golden, docs)
    metadata = _run_metadata(settings, eval_file, docs)
    metadata["index_dir"] = str(chroma_dir)
    run_dir.mkdir(parents=True, exist_ok=False)
    chroma_dir.mkdir(parents=True, exist_ok=False)

    try:
        n_chunks = ingest(chunk_size=cfg.chunk_size, overlap=cfg.chunk_overlap, chroma_dir=chroma_dir)
        metadata["embedding"] = get_model_metadata()
    except Exception as exc:
        path = run_dir / "error.json"
        write_report_json(path, {
            "schema_version": 1, "run_id": run_id, "config": asdict(cfg), "mode": mode,
            "timestamp": started_at.isoformat(timespec="seconds"),
            "stage": "ingest", "error_type": type(exc).__name__, "metadata": metadata,
        })
        raise RuntimeError(f"未能建立评估索引（{type(exc).__name__}），执行记录 {path}") from exc
    metadata["llm"] = None
    if mode == "generation":
        metadata["llm"] = {
            "model_id": settings.llm_model, "thinking": settings.llm_thinking,
            "max_tokens": settings.llm_max_tokens, "judge_enabled": use_judge,
        }

    rows = []
    for index, item in enumerate(golden, 1):
        print(f"[{index}/{len(golden)}] {item['id']}: {item['question'][:30]}")
        retrieval_start = time.perf_counter()
        try:
            chunks = retrieve(item["question"], top_k=cfg.top_k, chroma_dir=chroma_dir)
        except Exception as exc:
            row = _score_question(item, None)
            row["retrieval"]["error_type"] = type(exc).__name__
        else:
            row = _score_question(item, chunks)
        row["retrieval"]["duration_ms"] = round((time.perf_counter() - retrieval_start) * 1000, 3)
        if mode == "generation" and row["retrieval"]["status"] == "ok":
            _generate(row, chunks, use_judge=use_judge)
        row["bad_case_reasons"] = _bad_case_reasons(row)
        rows.append(row)

    out_of_scope = [row for row in rows if row["category"] == "out_of_scope"]
    in_scope = [row for row in rows if row["category"] != "out_of_scope"]
    status_counts = {
        stage: {status: sum(row[stage]["status"] == status for row in rows)
                for status in ("ok", "error", "skipped")}
        for stage in ("retrieval", "generation", "judge")
    }
    n_doc = sum(row["recall"] is not None for row in in_scope)
    n_evidence = sum(row["evidence"]["recall"] is not None for row in in_scope)
    n_judged = sum(row["judge"]["status"] == "ok" for row in in_scope)
    refusal = _mean(row["explicit_refusal"] for row in out_of_scope)
    report = ExperimentReport(
        run_id=run_id,
        config=asdict(cfg),
        mode=mode,
        timestamp=started_at.isoformat(timespec="seconds"),
        duration_sec=round(time.perf_counter() - start, 3),
        metadata=metadata,
        n_chunks=n_chunks,
        n_questions=len(rows),
        n_in_scope=len(in_scope),
        n_out_of_scope=len(out_of_scope),
        status_counts=status_counts,
        metric_sample_counts={"document": n_doc, "evidence": n_evidence, "judge": n_judged},
        recall_mean=_mean(row["recall"] for row in in_scope),
        precision_mean=_mean(row["precision"] for row in in_scope),
        mrr=_mean(row["rr"] for row in in_scope),
        hit_rate=_mean(row["hit"] for row in in_scope),
        evidence_recall_mean=_mean(row["evidence"]["recall"] for row in in_scope),
        evidence_mrr=_mean(row["evidence"]["rr"] for row in in_scope),
        evidence_hit_rate=_mean(row["evidence"]["hit"] for row in in_scope),
        accuracy_mean=_mean(row["judge"]["accuracy"] for row in in_scope),
        faithfulness_mean=_mean(row["judge"]["faithfulness"] for row in in_scope),
        completeness_mean=_mean(row["judge"]["completeness"] for row in in_scope),
        judge_avg_mean=_mean(row["judge"]["avg"] for row in in_scope),
        out_of_scope={"n_questions": len(out_of_scope),
                      "n_generation_ok": sum(row["generation"]["status"] == "ok" for row in out_of_scope),
                      "explicit_refusals": sum(row["explicit_refusal"] is True for row in out_of_scope),
                      "explicit_refusal_rate": refusal},
        per_question=rows,
        bad_cases=[row for row in rows if row["bad_case_reasons"]],
    )
    if include_context_sizes:
        from src.ingest import get_embedder

        report.retrieved_context = attach_context_sizes(report, get_embedder().tokenizer)
        report.metadata["context_definition"] = CONTEXT_DEFINITION
    return report


def save_report(report: ExperimentReport, *, reports_dir: Path | None = None) -> Path:
    from src.config import settings

    reports_dir = reports_dir if reports_dir is not None else settings.reports_dir
    path = reports_dir / report.run_id / "report.json"
    data = asdict(report)
    if report.retrieved_context is None:
        del data["retrieved_context"]
    write_report_json(path, data)
    with (path.parent / "summary.md").open("x", encoding="utf-8") as file:
        file.write(_summary_markdown(report))
    return path


def write_report_json(path: Path, data: dict) -> None:
    payload = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)
    with path.open("x", encoding="utf-8") as file:
        file.write(payload + "\n")


def _summary_markdown(report: ExperimentReport) -> str:
    metrics = [
        ("文档 Recall", report.recall_mean, "document"),
        ("文档 Precision", report.precision_mean, "document"),
        ("文档 MRR", report.mrr, "document"),
        ("文档 Hit Rate", report.hit_rate, "document"),
        ("证据 Recall", report.evidence_recall_mean, "evidence"),
        ("证据 MRR", report.evidence_mrr, "evidence"),
        ("证据 Hit Rate", report.evidence_hit_rate, "evidence"),
        ("准确性", report.accuracy_mean, "judge"),
        ("忠实度", report.faithfulness_mean, "judge"),
        ("完整性", report.completeness_mean, "judge"),
    ]
    pending = sum(row["evidence_status"] == "pending_review" for row in report.per_question)
    lines = [
        "# RAG 评估结果",
        "",
        f"运行 ID `{report.run_id}` · 模式 `{report.mode}` · {report.timestamp}",
        "",
        f"范围内 {report.n_in_scope} 题，范围外 {report.n_out_of_scope} 题，"
        f"分块 {report.n_chunks} 个，耗时 {report.duration_sec:.3f} 秒。",
        "",
        f"待人工复核的证据标注共 {pending} 题。证据指标是当前引文标注下的诊断结果。",
        "",
        "| 指标 | 值 | 样本数 |",
        "|---|---:|---:|",
    ]
    lines.extend(
        f"| {name} | {_format(score)} | {report.metric_sample_counts[scope]} |"
        for name, score, scope in metrics
    )
    if report.retrieved_context is not None:
        context = report.retrieved_context
        lines.extend([
            "",
            f"成功检索的全部查询平均上下文长度为 {context['chars']['mean']:.2f} 字符、"
            f"{context['bge_tokens']['mean']:.2f} BGE tokens，含语料外题。",
        ])
    lines.extend([
        "",
        f"检出 {len(report.bad_cases)} 个失败案例。",
        f"阶段执行错误数 {sum(counts['error'] for counts in report.status_counts.values())}。",
        "",
        "配置、适用范围、逐题排序和失败案例见 [report.json](report.json)。",
        "",
    ])
    return "\n".join(lines)


def _format(score: float | None, precision: int = 3) -> str:
    return f"{score:.{precision}f}" if score is not None else "N/A"


def print_summary(report: ExperimentReport) -> None:
    counts = report.metric_sample_counts
    print(f"\n--- {report.config['name']} · {report.mode} ---")
    print(f"范围内题数 {report.n_in_scope}，范围外题数 {report.n_out_of_scope}，分块 {report.n_chunks}")
    print(f"文档级 (n={counts['document']}) Recall {_format(report.recall_mean)} · "
          f"Precision {_format(report.precision_mean)} · MRR {_format(report.mrr)} · Hit {_format(report.hit_rate)}")
    print(f"证据级 (n={counts['evidence']}) Recall {_format(report.evidence_recall_mean)} · "
          f"MRR {_format(report.evidence_mrr)} · Hit {_format(report.evidence_hit_rate)}")
    if report.mode == "generation":
        print(f"评审 (n={counts['judge']}) 准确性 {_format(report.accuracy_mean, 2)} · "
              f"忠实度 {_format(report.faithfulness_mean, 2)} · 完整性 {_format(report.completeness_mean, 2)}")
    print(f"失败案例 {len(report.bad_cases)}，耗时 {report.duration_sec:.3f} s")
    if report.has_errors:
        print(f"存在执行错误 {report.status_counts}")


def compare_reports(reports: list[ExperimentReport]) -> str:
    lines = [
        "| 配置 | chunk_size | overlap | top_k | 文档 Recall | 文档 MRR | 证据 Recall | 证据 MRR | Bad cases |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in reports:
        cfg = row.config
        lines.append(
            f"| {cfg['name']} | {cfg['chunk_size']} | {cfg['chunk_overlap']} | {cfg['top_k']} | "
            f"{_format(row.recall_mean)} | {_format(row.mrr)} | {_format(row.evidence_recall_mean)} | "
            f"{_format(row.evidence_mrr)} | {len(row.bad_cases)} |"
        )
    return "\n".join(lines) + "\n"
