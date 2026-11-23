"""Reject incompatible development runs using lightweight report fixtures."""

import json
import shutil
import sys
from copy import deepcopy
from dataclasses import asdict
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest

from src.eval.datasets import EvaluationDataset
from src.eval.runner import ExperimentConfig
from src.eval.suite import (
    DIAGNOSTIC_QIDS, MODEL_ID, MODEL_REVISION, comparison_fingerprint, run_suite, validate_run,
)


@pytest.fixture
def comparison_run():
    config = ExperimentConfig("chunk_300", 300, 50, 4)
    dataset = EvaluationDataset(
        "dev", Path("golden.jsonl"), "dataset", (("q01", "Question?", "factoid"),), 1, 1, 1,
    )
    embedding = {"model_id": "fixed", "revision": "pinned"}
    metadata = {
        "git": {"head": "snapshot", "source_sha256": "source", "dirty": True},
        "inputs": {"dataset": {"sha256": "dataset"}, "corpus_sha256": "corpus"},
        "runtime": {"python": "3.10"},
        "embedding_configuration": embedding | {"device": "cpu"},
        "metric_definitions": {"doc_rr": "raw-rank"},
        "embedding": embedding,
        "llm": None,
    }
    report = SimpleNamespace(
        mode="retrieval", config=asdict(config), metadata=metadata, has_errors=False,
        status_counts={"retrieval": {"ok": 1}, "generation": {"skipped": 1},
                       "judge": {"skipped": 1}},
        metric_sample_counts={"document": 1, "evidence": 1, "judge": 0},
        per_question=[{"qid": "q01", "question": "Question?", "category": "factoid",
                       "retrieved_chunks": [None, None, None, None]}],
    )
    fingerprint = comparison_fingerprint(deepcopy(metadata))
    return report, config, dataset, fingerprint, embedding


def test_controlled_comparison_accepts_complete_matching_run(comparison_run):
    validate_run(*comparison_run)


@pytest.mark.parametrize(("section", "key"), [
    ("git", "source_sha256"),
    ("inputs", "corpus_sha256"),
    ("inputs", "dataset"),
    ("runtime", "python"),
    ("embedding_configuration", "revision"),
    ("metric_definitions", "doc_rr"),
])
def test_controlled_comparison_rejects_fingerprint_drift(comparison_run, section, key):
    report = comparison_run[0]
    report.metadata[section][key] = "changed"
    with pytest.raises(RuntimeError, match=section):
        validate_run(*comparison_run)


def test_controlled_comparison_rejects_omitted_retrieval(comparison_run):
    comparison_run[0].per_question[0]["retrieved_chunks"].pop()
    with pytest.raises(RuntimeError, match="Top-4"):
        validate_run(*comparison_run)


def test_controlled_comparison_rejects_query_changes(comparison_run):
    comparison_run[0].per_question[0]["question"] = "A new question?"
    with pytest.raises(RuntimeError, match="问题、顺序或类别"):
        validate_run(*comparison_run)

@pytest.fixture
def offline_suite(tmp_path, monkeypatch):
    """Run real orchestration and file output over light fake model/Chroma boundaries."""
    project_root = Path(__file__).resolve().parents[1]
    docs_dir = tmp_path / "data" / "docs"
    shutil.copytree(project_root / "data" / "docs", docs_dir)
    eval_file = tmp_path / "data" / "eval" / "golden_qa.jsonl"
    eval_file.parent.mkdir()
    shutil.copyfile(project_root / "data" / "eval" / "golden_qa.jsonl", eval_file)
    settings = SimpleNamespace(
        project_root=tmp_path, docs_dir=docs_dir, eval_file=eval_file,
        reports_dir=tmp_path / "outputs" / "baseline", eval_indexes_dir=tmp_path / ".eval_indexes",
        embed_model=MODEL_ID, embed_revision=MODEL_REVISION, embed_device="cpu",
        embed_local_files_only=True,
    )
    backend = SimpleNamespace(ingested={}, retrieved=[], fail_at=None)

    def ingest(*, chunk_size, overlap, chroma_dir):
        assert chroma_dir.is_dir() and chroma_dir.parent == settings.eval_indexes_dir
        assert chroma_dir not in backend.ingested
        backend.ingested[chroma_dir] = (chunk_size, overlap)
        if chunk_size == backend.fail_at:
            raise ValueError("simulated index failure")
        return 6

    def retrieve(question, *, top_k, chroma_dir):
        chunk_size, _ = backend.ingested[chroma_dir]
        backend.retrieved.append((chroma_dir, top_k, question))
        return [
            SimpleNamespace(
                chunk_id=f"{chunk_size}-{index}", doc_id="01-path-params.md",
                text=f"A mocked retrieved chunk {index}.", score=1.0 / (index + 1),
            )
            for index in range(top_k)
        ]

    def tokenizer(texts, *, add_special_tokens, padding, truncation, verbose):
        assert not any((add_special_tokens, padding, truncation, verbose))
        return {"input_ids": [list(range(len(text.split()))) for text in texts]}

    embedding = {
        "model_id": MODEL_ID, "revision": MODEL_REVISION, "device": "cpu",
        "query_instruction": "none", "normalized": True,
    }
    for name, bindings in {
        "src.config": {"settings": settings},
        "src.ingest": {
            "ingest": ingest, "get_model_metadata": lambda: embedding,
            "get_embedder": lambda: SimpleNamespace(tokenizer=tokenizer),
        },
        "src.retriever": {"retrieve": retrieve},
    }.items():
        module = ModuleType(name)
        vars(module).update(bindings)
        monkeypatch.setitem(sys.modules, name, module)
    return settings, backend


def _read_strict_json(path):
    def reject(value):
        pytest.fail(f"Invalid JSON number {value}")
    return json.loads(path.read_text(encoding="utf-8"), parse_constant=reject)


def test_suite_keeps_one_input_matrix_and_distinct_indexes(offline_suite):
    settings, backend = offline_suite
    directory = run_suite()
    comparison = _read_strict_json(directory / "comparison.json")
    diagnostics = _read_strict_json(directory / "retrieval_diagnostics.json")

    assert directory.parent == settings.project_root / "outputs" / "phase2" / "chunk-size"
    assert list(backend.ingested.values()) == [(200, 50), (300, 50), (400, 50)]
    assert len(backend.ingested) == 3
    runs = comparison["runs"]
    assert [entry["config"]["top_k"] for entry in runs] == [4, 4, 4]
    assert comparison["dataset"]["n_questions"] == 25
    original_queries = None
    for run, (index_dir, (size, _)) in zip(runs, backend.ingested.items()):
        report = _read_strict_json(directory / run["report"])
        assert report["metadata"]["inputs"] == comparison["fingerprint"]["inputs"]
        assert report["metadata"]["index_dir"] == str(index_dir)
        calls = [(k, q) for path, k, q in backend.retrieved if path == index_dir]
        assert [k for k, _ in calls] == [4] * 25 + [6] * len(DIAGNOSTIC_QIDS)
        queries = tuple(q for _, q in calls[:25])
        if size == 200:
            original_queries = queries
        assert queries == original_queries
        oos = next(row for row in report["per_question"] if row["category"] == "out_of_scope")
        assert oos["recall"] is None and oos["evidence"]["recall"] is None
        assert all(row["retrieved_context"]["chars"] > 0 for row in report["per_question"])
        full = diagnostics["rankings"][str(size)]
        assert [row["qid"] for row in full] == list(DIAGNOSTIC_QIDS)
        assert all(len(row["full_ranked_chunks"]) == 6 for row in full)


def test_suite_second_config_failure_preserves_existing_and_completed_reports(offline_suite):
    settings, backend = offline_suite
    old = settings.reports_dir / "prior" / "report.json"
    old.parent.mkdir(parents=True)
    old.write_text("preserve", encoding="utf-8")
    backend.fail_at = 300

    with pytest.raises(RuntimeError, match="分块对比未完成"):
        run_suite()

    suite_root = settings.project_root / "outputs" / "phase2" / "chunk-size"
    (directory,) = suite_root.iterdir()
    error = _read_strict_json(directory / "error.json")
    assert [entry["chunk_size"] for entry in error["completed_configs"]] == [200]
    assert not (directory / "comparison.json").exists()
    (completed_report,) = directory.glob("*/report.json")
    assert _read_strict_json(completed_report)["config"]["chunk_size"] == 200
    assert old.read_text(encoding="utf-8") == "preserve"
