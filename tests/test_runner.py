"""Evaluation runner contract with in-memory retrieval and no external services."""

import json
import sys
from types import ModuleType, SimpleNamespace

import pytest

@pytest.fixture
def offline_run(tmp_path, monkeypatch):
    """Provide real input/output files and replace the Embedder/Chroma boundary."""
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "target.md").write_text("Unrelated text.\n\nThe expected evidence.", encoding="utf-8")
    dataset = tmp_path / "gold.jsonl"
    dataset.write_text("\n".join(json.dumps(row) for row in [
        {
            "id": "answerable",
            "question": "What is supported?",
            "reference_answer": "Expected answer",
            "relevant_docs": ["target.md"],
            "relevant_evidence": [{
                "id": "supported",
                "alternatives": [{"doc_id": "target.md", "quote": "The expected evidence."}],
            }],
            "evidence_status": "pending_review",
            "category": "factoid",
        },
        {
            "id": "unanswerable",
            "question": "Another topic?",
            "reference_answer": "Unsupported",
            "relevant_docs": [],
            "relevant_evidence": [],
            "category": "out_of_scope",
        },
    ]), encoding="utf-8")
    settings = SimpleNamespace(
        project_root=tmp_path,
        docs_dir=docs,
        eval_file=dataset,
        reports_dir=tmp_path / "outputs" / "baseline",
        eval_indexes_dir=tmp_path / ".eval_indexes",
        embed_model="fixture",
        embed_revision="fixture-revision",
        embed_device="cpu",
        embed_local_files_only=True,
        llm_model="test-model",
        llm_thinking="disabled",
        llm_max_tokens=1024,
    )
    used_indexes = []

    def ingest(*, chunk_size, overlap, chroma_dir):
        assert (chunk_size, overlap) == (300, 50)
        used_indexes.append(chroma_dir)
        return 3

    def retrieve(question, *, top_k, chroma_dir):
        assert top_k == 4
        assert chroma_dir == used_indexes[-1]
        return [
            SimpleNamespace(chunk_id="a", doc_id="target.md", text="Unrelated text.", score=0.9),
            SimpleNamespace(chunk_id="b", doc_id="other.md", text="Other result.", score=0.8),
            SimpleNamespace(chunk_id="c", doc_id="target.md", text="The expected evidence.", score=0.7),
        ]

    def unexpected_model_call(*args, **kwargs):
        pytest.fail("Retrieval-only evaluation touched a model call")

    for name, attrs in {
        "src.config": {"settings": settings},
        "src.ingest": {"ingest": ingest, "get_model_metadata": lambda: {"model_id": "fixture"}},
        "src.retriever": {"retrieve": retrieve},
        "src.rag": {"answer_from_chunks": unexpected_model_call, "answer": unexpected_model_call},
        "src.llm": {"chat": unexpected_model_call},
    }.items():
        module = ModuleType(name)
        vars(module).update(attrs)
        monkeypatch.setitem(sys.modules, name, module)
    return settings, used_indexes


def test_retrieval_baseline_keeps_ranks_and_disables_llm(offline_run):
    from src.eval import runner

    settings, used_indexes = offline_run
    config = runner.ExperimentConfig("baseline", 300, 50, 4)

    first = runner.run_experiment(config, use_judge=False)
    path = runner.save_report(first)
    second = runner.run_experiment(config, use_judge=False)
    second_path = runner.save_report(second)

    assert first.run_id != second.run_id
    assert path == settings.reports_dir / first.run_id / "report.json"
    assert second_path != path
    assert used_indexes == [
        settings.eval_indexes_dir / first.run_id,
        settings.eval_indexes_dir / second.run_id,
    ]
    with pytest.raises(FileExistsError):
        runner.save_report(first)

    data = json.loads(path.read_text(encoding="utf-8"), parse_constant=lambda value: pytest.fail(value))
    answerable, out_of_scope = data["per_question"]
    assert data["mode"] == "retrieval"
    assert data["n_in_scope"] == 1
    assert data["n_out_of_scope"] == 1
    assert data["recall_mean"] == 1
    assert data["mrr"] == 1
    assert data["evidence_mrr"] == 1 / 3
    assert data["judge_avg_mean"] is None
    assert data["bad_cases"] == []
    assert [chunk["rank"] for chunk in answerable["retrieved_chunks"]] == [1, 2, 3]
    assert answerable["retrieved_docs"] == ["target.md", "other.md"]
    assert answerable["evidence"]["matched_evidence_ids"] == ["supported"]
    assert answerable["judge"]["status"] == "skipped"
    assert out_of_scope["recall"] is None
    assert out_of_scope["evidence"]["recall"] is None

def test_document_mrr_counts_duplicate_raw_chunk_positions(offline_run, monkeypatch):
    from src.eval import runner

    def retrieve(*args, **kwargs):
        return [
            SimpleNamespace(chunk_id="a", doc_id="other.md", text="Unrelated.", score=0.9),
            SimpleNamespace(chunk_id="b", doc_id="other.md", text="Unrelated again.", score=0.8),
            SimpleNamespace(chunk_id="c", doc_id="target.md", text="The expected evidence.", score=0.7),
        ]

    monkeypatch.setattr(sys.modules["src.retriever"], "retrieve", retrieve)
    report = runner.run_experiment(runner.ExperimentConfig("baseline", 300, 50, 4))
    assert report.mrr == 1 / 3
    assert report.evidence_mrr == 1 / 3
    assert report.precision_mean == 1 / 2


def test_context_sizes_use_all_raw_ranked_chunks_with_exact_tokenizer_options(offline_run, monkeypatch):
    from src.eval import runner

    def retrieve(question, *, top_k, chroma_dir):
        if question == "Another topic?":
            return []
        return [
            SimpleNamespace(chunk_id="a", doc_id="target.md", text="甲", score=0.9),
            SimpleNamespace(chunk_id="b", doc_id="target.md", text="AB", score=0.8),
            SimpleNamespace(chunk_id="c", doc_id="other.md", text="丙丁", score=0.7),
        ]

    def tokenize(texts, **kwargs):
        assert texts == ["甲\n\nAB\n\n丙丁", ""]
        assert kwargs == {"add_special_tokens": False, "padding": False,
                          "truncation": False, "verbose": False}
        return {"input_ids": [[1, 2, 3, 4, 5], []]}

    monkeypatch.setattr(sys.modules["src.retriever"], "retrieve", retrieve)
    monkeypatch.setattr(sys.modules["src.ingest"], "get_embedder",
                        lambda: SimpleNamespace(tokenizer=tokenize), raising=False)
    report = runner.run_experiment(
        runner.ExperimentConfig("context", 300, 50, 4), include_context_sizes=True,
    )
    path = runner.save_report(report)
    data = json.loads(path.read_text(encoding="utf-8"), parse_constant=lambda value: pytest.fail(value))
    assert [row["retrieved_context"] for row in data["per_question"]] == [
        {"chars": 9, "bge_tokens": 5}, {"chars": 0, "bge_tokens": 0},
    ]
    assert data["retrieved_context"]["chars"]["mean"] == 4.5
    assert data["retrieved_context"]["bge_tokens"]["mean"] == 2.5
    assert data["metric_sample_counts"] == {"document": 1, "evidence": 1, "judge": 0}


def test_invalid_evidence_quote_fails_before_index_build(offline_run):
    from src.eval import runner

    settings, used_indexes = offline_run
    content = settings.eval_file.read_text(encoding="utf-8").replace("The expected evidence.", "Invalid quote.")
    settings.eval_file.write_text(content, encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid quote"):
        runner.run_experiment(runner.ExperimentConfig("baseline", 300, 50, 4))
    assert used_indexes == []

def test_generation_and_judge_failures_remain_separate_from_retrieval(offline_run, monkeypatch):
    from src.eval import judge as judge_module, runner

    def answer(question, chunks):
        assert len(chunks) == 3
        if question == "Another topic?":
            raise TimeoutError("simulated provider timeout")
        return SimpleNamespace(answer="Expected answer")

    monkeypatch.setattr(sys.modules["src.rag"], "answer_from_chunks", answer)
    monkeypatch.setattr(judge_module, "chat", lambda *args, **kwargs: "invalid json")
    report = runner.run_experiment(
        runner.ExperimentConfig("online", 300, 50, 4), use_judge=True, mode="generation",
    )

    answerable, out_of_scope = report.per_question
    assert report.has_errors
    assert report.status_counts["retrieval"] == {"ok": 2, "error": 0, "skipped": 0}
    assert report.status_counts["generation"] == {"ok": 1, "error": 1, "skipped": 0}
    assert report.status_counts["judge"] == {"ok": 0, "error": 1, "skipped": 1}
    assert report.recall_mean == 1
    assert report.judge_avg_mean is None
    assert report.bad_cases == []
    assert answerable["judge"]["error_type"] == "JudgeResponseError"
    assert out_of_scope["generation"]["error_type"] == "TimeoutError"
    assert out_of_scope["explicit_refusal"] is None


def test_empty_retrieval_is_scored_as_miss_and_oos_is_excluded(offline_run, monkeypatch):
    from src.eval import runner

    monkeypatch.setattr(sys.modules["src.retriever"], "retrieve", lambda *a, **k: [])
    report = runner.run_experiment(runner.ExperimentConfig("empty", 300, 50, 4))
    assert report.metric_sample_counts["document"] == 1
    assert report.metric_sample_counts["evidence"] == 1
    assert report.recall_mean == report.mrr == report.hit_rate == 0
    assert report.evidence_recall_mean == report.evidence_mrr == report.evidence_hit_rate == 0
    assert report.per_question[0]["retrieved_chunks"] == []
    assert report.per_question[1]["recall"] is None
    assert report.per_question[1]["evidence"]["recall"] is None
    assert report.status_counts["retrieval"]["ok"] == 2


def test_failed_ingest_preserves_previous_run_and_records_failure(offline_run, monkeypatch):
    from src.eval import runner

    settings, _ = offline_run
    config = runner.ExperimentConfig("baseline", 300, 50, 4)
    previous = runner.save_report(runner.run_experiment(config))
    contents = previous.read_bytes()
    def fail(**kwargs):
        raise RuntimeError("simulated embedding failure")
    monkeypatch.setattr(sys.modules["src.ingest"], "ingest", fail)
    with pytest.raises(RuntimeError, match="RuntimeError"):
        runner.run_experiment(config)
    assert previous.read_bytes() == contents
    failures = list(settings.reports_dir.glob("*/error.json"))
    assert len(failures) == 1
    error = json.loads(failures[0].read_text(encoding="utf-8"))
    assert error["stage"] == "ingest"
    assert error["error_type"] == "RuntimeError"
