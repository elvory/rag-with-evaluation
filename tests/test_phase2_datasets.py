"""Regression tests for the fixed dev split and the formal holdout gate."""

import hashlib
import json
from pathlib import Path

import pytest

from src.eval.datasets import select_dataset, validate_frozen_inputs


def _write_rows(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


def _row(qid):
    return {
        "id": qid, "question": f"Question {qid}?", "reference_answer": "An answer.",
        "category": "factoid", "relevant_docs": ["example.md"],
        "relevant_evidence": [{
            "id": f"{qid}.e1", "alternatives": [{"doc_id": "example.md", "quote": "An answer."}],
        }],
    }


def test_draft_is_not_a_formal_holdout(tmp_path):
    folder = tmp_path / "data" / "eval"
    _write_rows(folder / "holdout_draft.jsonl", [dict(_row("h01"), review_status="pending_review")])

    with pytest.raises(ValueError, match="未冻结"):
        select_dataset("holdout", tmp_path)


def test_dev_uses_original_order_and_rejects_replaced_id(tmp_path):
    root = Path(__file__).resolve().parents[1]
    original = select_dataset("dev", root)
    assert len(original.questions) == 25
    assert original.n_in_scope == 24
    assert original.n_evidence_units == 41

    rows = [_row(f"q{i:02}") for i in range(1, 25)] + [_row("replaced")]
    _write_rows(tmp_path / "data" / "eval" / "golden_qa.jsonl", rows)
    with pytest.raises(ValueError, match="q01 至 q25"):
        select_dataset("dev", tmp_path)


def _write_frozen_fixture(project, *, pending=False):
    folder = project / "data" / "eval"
    _write_rows(folder / "golden_qa.jsonl", [_row("q01")])
    paths = folder / "holdout_frozen.jsonl", folder / "holdout_frozen.lock.json"
    rows = [dict(_row(f"h{i:02}"), review_status="human_approved", evidence_status="human_approved")
            for i in range(1, 9)]
    if pending:
        rows[-1]["evidence_status"] = "pending_review"
    _write_rows(paths[0], rows)
    lock = {
        "schema_version": 1, "dataset_sha256": hashlib.sha256(paths[0].read_bytes()).hexdigest(),
        "approved_ids": [row["id"] for row in rows], "corpus_sha256": "b" * 64,
        "metrics_sha256": "a" * 64,
        "embedding": {"model_id": "fixture", "revision": "v1", "distance": "cosine"},
        "approved_config": {"chunk_size": 300, "chunk_overlap": 50, "top_k": 4},
    }
    paths[1].write_text(json.dumps(lock), encoding="utf-8")
    return paths[0], lock


def test_frozen_gate_checks_every_review_status(tmp_path):
    _write_frozen_fixture(tmp_path, pending=True)

    with pytest.raises(ValueError, match="h08 缺少完整的人工复核状态"):
        select_dataset("holdout", tmp_path)


def test_frozen_gate_checks_hash_and_controlled_inputs(tmp_path):
    path, lock = _write_frozen_fixture(tmp_path)
    dataset = select_dataset("holdout", tmp_path)
    metadata = {
        "embedding_configuration": dict(lock["embedding"]),
        "inputs": {
            "dataset": {"sha256": lock["dataset_sha256"]}, "corpus_sha256": lock["corpus_sha256"],
        },
        "git": {"source_files": {"src/eval/metrics.py": lock["metrics_sha256"]}},
    }
    validate_frozen_inputs(dataset, metadata)
    metadata["inputs"]["corpus_sha256"] = "changed"
    with pytest.raises(ValueError, match="corpus_sha256"):
        validate_frozen_inputs(dataset, metadata)

    path.write_text(path.read_text(encoding="utf-8").replace("Question h01?", "Edited question?"),
                    encoding="utf-8")
    with pytest.raises(ValueError, match="SHA-256"):
        select_dataset("holdout", tmp_path)
