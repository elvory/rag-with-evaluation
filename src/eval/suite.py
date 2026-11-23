"""Run the preregistered development comparison with one cached embedder."""

from __future__ import annotations

import math
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import fmean, median
from uuid import uuid4

from src.eval.datasets import CHUNK_SIZES, EvaluationDataset, select_dataset
from src.eval.metrics import evaluate_evidence
from src.eval.runner import (
    ExperimentConfig,
    ExperimentReport,
    capture_run_metadata,
    run_experiment,
    save_report,
    write_report_json,
)

BASELINE_SIZE = 300
OVERLAP = 50
TOP_K = 4
MODEL_ID = "BAAI/bge-small-zh-v1.5"
MODEL_REVISION = "7999e1d3359715c523056ef9478215996d62a620"
DIAGNOSTIC_QIDS = ("q02", "q04", "q17", "q25")
SELECTION_RULE = (
    "Rank development configurations by evidence Recall@4 descending, then evidence MRR@4 "
    "descending, then mean BGE context tokens ascending. If still tied, report the tie."
)
CONTEXT_DEFINITION = (
    "Join retrieved chunk texts in raw rank order with two newlines. "
    "Character count is Python len. Tokens use the pinned BGE tokenizer "
    "without special tokens, padding or truncation. Prompt headers and query are excluded."
)


def comparison_fingerprint(metadata: dict) -> dict:
    """Fields that must be identical for all runs, excluding output paths."""
    return {
        "git": {
            "head": metadata["git"]["head"],
            "source_sha256": metadata["git"]["source_sha256"],
        },
        "inputs": metadata["inputs"],
        "runtime": metadata["runtime"],
        "embedding_configuration": metadata["embedding_configuration"],
        "metric_definitions": metadata["metric_definitions"],
    }


def _verify_unchanged(expected: dict, actual: dict) -> None:
    changed = [key for key, value in expected.items() if actual.get(key) != value]
    if changed:
        raise RuntimeError(f"受控变量发生变化，取消对比：{', '.join(changed)}")


def validate_run(
    report: ExperimentReport, config: ExperimentConfig, dataset: EvaluationDataset,
    fingerprint: dict, embedding: dict,
) -> None:
    """Reject incompatible or partial report data before publishing a comparison."""
    _verify_unchanged(fingerprint, comparison_fingerprint(report.metadata))
    if (
        report.mode != "retrieval" or report.metadata.get("llm") is not None
        or report.config != asdict(config) or report.metadata.get("embedding") != embedding
    ):
        raise RuntimeError("评估配置、运行模式或实际嵌入模型与对比协议不一致")
    questions = tuple((row["qid"], row["question"], row["category"]) for row in report.per_question)
    if questions != dataset.questions:
        raise RuntimeError("逐题问题、顺序或类别与开发集不一致")
    if (
        report.has_errors
        or report.status_counts["retrieval"]["ok"] != len(questions)
        or report.status_counts["generation"]["skipped"] != len(questions)
        or report.status_counts["judge"]["skipped"] != len(questions)
        or report.metric_sample_counts != {
            "document": dataset.n_in_scope, "evidence": dataset.n_with_evidence, "judge": 0,
        }
        or any(len(row["retrieved_chunks"]) != TOP_K for row in report.per_question)
    ):
        raise RuntimeError("检索、评估样本数或 Top-4 结果不完整，取消对比")


def _attach_context_sizes(report: ExperimentReport, tokenizer) -> dict:
    texts = ["\n\n".join(chunk["text"] for chunk in row["retrieved_chunks"])
             for row in report.per_question]
    token_ids = tokenizer(
        texts, add_special_tokens=False, padding=False, truncation=False, verbose=False,
    )["input_ids"]

    for row, text, ids in zip(report.per_question, texts, token_ids):
        row["retrieved_context"] = {"chars": len(text), "bge_tokens": len(ids)}
    return {
        key: _describe([row["retrieved_context"][key] for row in report.per_question])
        for key in ("chars", "bge_tokens")
    }


def _describe(values: list[int]) -> dict:
    sorted_values = sorted(values)
    return {
        "mean": fmean(values), "median": median(values),
        "p95_nearest_rank": sorted_values[math.ceil(0.95 * len(values)) - 1],
        "max": sorted_values[-1],
    }


def _full_rank_diagnostics(report: ExperimentReport, retrieve) -> list[dict]:
    rows = {row["qid"]: row for row in report.per_question}
    index_dir = Path(report.metadata["index_dir"])
    diagnostics = []
    for qid in DIAGNOSTIC_QIDS:
        row = rows[qid]
        ranked = [
            {"rank": rank, "chunk_id": chunk.chunk_id, "doc_id": chunk.doc_id,
             "text": chunk.text, "score": chunk.score}
            for rank, chunk in enumerate(
                retrieve(row["question"], top_k=report.n_chunks, chroma_dir=index_dir), 1,
            )
        ]
        if len(ranked) != report.n_chunks or len({c["chunk_id"] for c in ranked}) != report.n_chunks:
            raise RuntimeError(f"{qid} 的诊断排序未覆盖全部 {report.n_chunks} 个分块")
        first_doc_rank = next((c["rank"] for c in ranked if c["doc_id"] in row["relevant_docs"]), None)
        evidence_ranks = []
        for unit in row["relevant_evidence"]:
            rr = evaluate_evidence(ranked, [unit])["rr"]
            first_rank = round(1 / rr) if rr else None
            evidence_ranks.append({
                "id": unit["id"], "exists_in_index": first_rank is not None,
                "first_full_rank": first_rank,
            })
        top4 = [chunk["chunk_id"] for chunk in row["retrieved_chunks"]]
        diagnostics.append({
            "qid": qid, "n_indexed_chunks": report.n_chunks,
            "first_relevant_doc_rank": first_doc_rank, "evidence_unit_ranks": evidence_ranks,
            "primary_top4": top4,
            "top4_matches_full_prefix": top4 == [chunk["chunk_id"] for chunk in ranked[:TOP_K]],
            "full_ranked_chunks": ranked,
        })
    return diagnostics


def _paired_deltas(baseline: ExperimentReport, candidate: ExperimentReport) -> list[dict]:
    paired = []
    for before, after in zip(baseline.per_question, candidate.per_question):
        evidence_deltas = {
            name: after["evidence"][name] - before["evidence"][name]
            if before["evidence"][name] is not None else None
            for name in ("recall", "rr", "hit")
        }
        paired.append({
            "qid": before["qid"],
            "document_delta": {
                name: after[name] - before[name] if before[name] is not None else None
                for name in ("recall", "precision", "rr", "hit")
            },
            "evidence_delta": evidence_deltas,
            "context_delta": {
                unit: after["retrieved_context"][unit] - before["retrieved_context"][unit]
                for unit in ("chars", "bge_tokens")
            },
            "evidence_coverage_before": before["evidence"]["matched_evidence_ids"],
            "evidence_coverage_after": after["evidence"]["matched_evidence_ids"],
        })
    return paired


def _run_summary(report: ExperimentReport, report_path: Path, root: Path, contexts: dict) -> dict:
    return {
        "run_id": report.run_id, "config": report.config, "n_chunks": report.n_chunks,
        "report": report_path.relative_to(root).as_posix(),
        "duration_sec": report.duration_sec,
        "metric_sample_counts": report.metric_sample_counts,
        "status_counts": report.status_counts,
        "document": {"recall": report.recall_mean, "precision": report.precision_mean,
                     "mrr": report.mrr, "hit_rate": report.hit_rate},
        "evidence": {"recall": report.evidence_recall_mean, "mrr": report.evidence_mrr,
                     "hit_rate": report.evidence_hit_rate},
        "retrieved_context": contexts,
        "n_bad_cases": len(report.bad_cases),
    }


def _markdown(comparison: dict) -> str:
    dataset = comparison["dataset"]
    lines = [
        "# RAG 分块大小对比",
        "",
        f"开发集 {dataset['n_questions']} 题（范围内 {dataset['n_in_scope']} 题），"
        f"共 {dataset['n_evidence_units']} 个必要证据单元。"
        "证据指标沿用开发集的待复核标注。",
        "",
        "各组从独立索引开始，overlap 固定 50 字符，K 固定 4。"
        "300 字符为基准。以下 K 指实际原始切片排序。",
        "",
        "| 分块大小 | 分块数 | 文档 Recall / MRR / Hit | 证据 Recall / MRR / Hit | 平均字符数 | 平均 BGE tokens | 逐题报告 |",
        "|---:|---:|---|---|---:|---:|---|",
    ]
    for run in comparison["runs"]:
        doc, evidence = run["document"], run["evidence"]
        context = run["retrieved_context"]
        lines.append(
            f"| {run['config']['chunk_size']} | {run['n_chunks']} | "
            f"{doc['recall']:.4f} / {doc['mrr']:.4f} / {doc['hit_rate']:.4f} | "
            f"{evidence['recall']:.4f} / {evidence['mrr']:.4f} / {evidence['hit_rate']:.4f} | "
            f"{context['chars']['mean']:.1f} | {context['bge_tokens']['mean']:.1f} | "
            f"[报告]({run['report']}) |"
        )
    lines.extend([
        "",
        "上下文长度统计覆盖全部查询，只以原始检索片段拼接后计算。BGE tokens 使用本实验嵌入模型分词器，"
        "不含特殊 token、问题和生成提示词。详细分位数见 JSON。",
        "",
        "[对比指标和逐题配对差异](comparison.json) · [四题全索引排名诊断](retrieval_diagnostics.json)",
        "",
        "全索引诊断使用独立查询。全排名前缀与原始 Top-4 不同时，两次查询的排序不可直接等同。",
        "",
    ])
    return "\n".join(lines)


def run_suite() -> Path:
    """Evaluate only the development set and write a unique comparison directory."""
    from src.config import settings

    dataset = select_dataset("dev", settings.project_root)
    metadata = capture_run_metadata(dataset.path)
    fingerprint = comparison_fingerprint(metadata)
    configured = fingerprint["embedding_configuration"]
    if (configured["model_id"], configured["revision"]) != (MODEL_ID, MODEL_REVISION):
        raise ValueError("分块对比要求 Phase 1 固定的 BGE 模型及修订版本")
    if fingerprint["inputs"]["dataset"]["sha256"] != dataset.sha256:
        raise RuntimeError("开发集在读取期间发生变化")

    from src.ingest import get_embedder, get_model_metadata
    from src.retriever import retrieve

    timestamp = datetime.now(timezone.utc)
    suite_id = f"{timestamp:%Y%m%dT%H%M%SZ}-{uuid4().hex[:12]}"
    directory = settings.project_root / "outputs" / "phase2" / "chunk-size" / suite_id
    directory.mkdir(parents=True, exist_ok=False)
    summaries = []
    reports = {}
    diagnostics = {}
    try:
        embedding = get_model_metadata()
        for key in ("model_id", "revision", "device", "query_instruction", "normalized"):
            if embedding.get(key) != configured[key]:
                raise RuntimeError(f"实际嵌入模型参数 {key} 与配置不一致")
        tokenizer = get_embedder().tokenizer
        for size in CHUNK_SIZES:
            config = ExperimentConfig(f"chunk_{size}", size, OVERLAP, TOP_K)
            _verify_unchanged(fingerprint, comparison_fingerprint(capture_run_metadata(dataset.path)))
            report = run_experiment(config, mode="retrieval", eval_file=dataset.path, reports_dir=directory)
            validate_run(report, config, dataset, fingerprint, embedding)
            contexts = _attach_context_sizes(report, tokenizer)
            path = save_report(report, reports_dir=directory)
            diagnostics[str(size)] = _full_rank_diagnostics(report, retrieve)
            _verify_unchanged(fingerprint, comparison_fingerprint(capture_run_metadata(dataset.path)))
            summaries.append(_run_summary(report, path, directory, contexts))
            reports[size] = report
    except Exception as exc:
        write_report_json(directory / "error.json", {
            "suite_id": suite_id, "error_type": type(exc).__name__,
            "completed_configs": [row["config"] for row in summaries],
        })
        raise RuntimeError(
            f"分块对比未完成（{type(exc).__name__}: {exc}）。执行记录 {directory / 'error.json'}"
        ) from exc

    baseline = reports[BASELINE_SIZE]
    comparison = {
        "schema_version": 1, "suite_id": suite_id, "timestamp": timestamp.isoformat(timespec="seconds"),
        "mode": "retrieval", "dataset": {
            "split": dataset.split, "filename": dataset.path.name, "sha256": dataset.sha256,
            "n_questions": len(dataset.questions), "n_in_scope": dataset.n_in_scope,
            "n_evidence_units": dataset.n_evidence_units,
        },
        "git_dirty": metadata["git"]["dirty"],
        "fingerprint": fingerprint, "embedding": embedding,
        "design": {"chunk_sizes": CHUNK_SIZES, "baseline_chunk_size": BASELINE_SIZE,
                   "chunk_overlap": OVERLAP, "top_k": TOP_K, "context": CONTEXT_DEFINITION,
                   "selection_rule": SELECTION_RULE},
        "runs": summaries,
        "paired_delta_vs_300": {str(size): _paired_deltas(baseline, report)
                                for size, report in reports.items() if size != BASELINE_SIZE},
    }
    write_report_json(directory / "retrieval_diagnostics.json", {
        "suite_id": suite_id, "diagnostic_qids": DIAGNOSTIC_QIDS,
        "rankings": diagnostics,
    })
    with (directory / "comparison.md").open("x", encoding="utf-8") as file:
        file.write(_markdown(comparison))
    write_report_json(directory / "comparison.json", comparison)
    return directory
