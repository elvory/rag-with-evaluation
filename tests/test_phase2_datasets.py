"""Regression tests for the fixed dev split and the formal holdout gate."""

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from src.eval.datasets import phase3_fingerprints, select_dataset, validate_frozen_inputs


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


def test_formal_holdout_rejects_older_lock(tmp_path):
    _write_frozen_fixture(tmp_path)
    with pytest.raises(ValueError, match="schema_version=2"):
        select_dataset("holdout", tmp_path, require_phase3=True)


@pytest.fixture
def phase3_lock(tmp_path):
    git = shutil.which("git")
    if git is None:
        pytest.skip("Git is required for the formal holdout lock")
    subprocess.run([git, "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run([
        git, "-c", "user.name=RAG tests", "-c", "user.email=tests@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-qm", "Test execution source",
    ], cwd=tmp_path, check=True)
    source_commit = subprocess.check_output([git, "rev-parse", "HEAD"], cwd=tmp_path, text=True).strip()

    path, lock = _write_frozen_fixture(tmp_path)
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    draft_path = path.with_name("holdout_draft.jsonl")
    _write_rows(draft_path, [dict(row, review_status="pending_review", evidence_status="pending_review") for row in rows])
    approval_path = path.with_name("holdout_approval.json")
    record = {
        "draft_sha256": hashlib.sha256(draft_path.read_bytes()).hexdigest(),
        "approved_ids": lock["approved_ids"],
        "evidence_ids": [f"{row['id']}.e1" for row in rows],
        "out_of_scope_ids": [], "reviewer": "Test reviewer", "approved_at": "2026-11-24",
        "decision": "The questions and evidence are approved for the formal run.",
    }
    approval_path.write_text(json.dumps(record), encoding="utf-8")
    metadata = {
        "embedding_configuration": {
            **lock["embedding"], "device": "cpu", "local_files_only": True,
            "query_instruction": "none", "normalized": True,
        },
        "inputs": {
            "dataset": {"sha256": lock["dataset_sha256"]}, "corpus_sha256": lock["corpus_sha256"],
        },
        "git": {"source_files": {"src/eval/metrics.py": lock["metrics_sha256"]}, "source_sha256": "c" * 64},
        "runtime": {"python": "3.10.20"},
    }
    lock.update({
        **phase3_fingerprints(metadata, lock["approved_config"]),
        "schema_version": 2, "draft_sha256": record["draft_sha256"], "source_commit": source_commit,
        "approval_sha256": hashlib.sha256(approval_path.read_bytes()).hexdigest(),
        "embedding_runtime": {"embedding_dimension": 512, "max_seq_length": 512},
    })
    manifest = path.with_name("holdout_frozen.lock.json")
    manifest.write_text(json.dumps(lock), encoding="utf-8")
    return path, manifest, lock, metadata


@pytest.mark.parametrize(("section", "field", "value", "expected"), [
    ("runtime", "python", "3.11", "runtime_sha256"),
    ("git", "source_sha256", "d" * 64, "source_sha256"),
    ("embedding_configuration", "device", "cuda", "config_sha256"),
])
def test_phase3_lock_refuses_execution_drift(phase3_lock, tmp_path, section, field, value, expected):
    _, _, _, metadata = phase3_lock
    dataset = select_dataset("holdout", tmp_path, require_phase3=True)
    validate_frozen_inputs(dataset, metadata)

    metadata[section][field] = value
    with pytest.raises(ValueError, match=expected):
        validate_frozen_inputs(dataset, metadata)


def test_phase3_lock_cannot_move_to_unselected_chunk_size(phase3_lock, tmp_path):
    _, manifest, lock, _ = phase3_lock
    lock["approved_config"]["chunk_size"] = 200
    manifest.write_text(json.dumps(lock), encoding="utf-8")
    with pytest.raises(ValueError, match="300/50/4"):
        select_dataset("holdout", tmp_path, require_phase3=True)


def test_phase3_frozen_rows_must_equal_approved_draft(phase3_lock, tmp_path):
    path, manifest, lock, _ = phase3_lock
    path.write_text(path.read_text(encoding="utf-8").replace("Question h01?", "Edited question?"), encoding="utf-8")
    lock["dataset_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest.write_text(json.dumps(lock), encoding="utf-8")
    with pytest.raises(ValueError, match="与获批草稿"):
        select_dataset("holdout", tmp_path, require_phase3=True)
