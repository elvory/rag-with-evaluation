import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
DATASET = Path("data/eval/golden_qa.jsonl")
AUDIT = DATASET.with_name("evidence_review.json")


def test_development_evidence_review_matches_current_dataset():
    text = (ROOT / DATASET).read_text(encoding="utf-8")
    golden = {row["id"]: row for row in map(json.loads, text.splitlines())}
    audit = json.loads((ROOT / AUDIT).read_text(encoding="utf-8"))
    question_checks = {row["question_id"]: row for row in audit["questions"]}
    evidence_checks = {row["evidence_id"]: row for row in audit["evidence_checklist"]}

    assert audit["dataset_role"] == "development"
    assert audit["human_confirmation_status"] == "pending_review"
    assert audit["current_dataset_sha256"] == hashlib.sha256(text.encode("utf-8")).hexdigest()
    assert len(audit["questions"]) == len(question_checks) == len(golden) == 25
    assert set(question_checks) == set(golden)
    assert len(audit["evidence_checklist"]) == len(evidence_checks) == audit["current_evidence_count"] == 41
    assert {unit_id for unit_id, row in evidence_checks.items() if not row["original_alternatives"]} == {
        "q04.e3", "q05.e4",
    }

    expected_ids = set()
    for question_id, row in golden.items():
        question = question_checks[question_id]
        assert question["human_confirmation_status"] == "pending_review"
        assert question["official_sources"]
        assert question["current_question"] == row["question"]
        assert question["current_reference_answer"] == row["reference_answer"]
        assert question["current_relevant_docs"] == row["relevant_docs"]
        evidence_ids = [unit["id"] for unit in row["relevant_evidence"]]
        assert question["evidence_ids"] == evidence_ids
        if question_id == "q24":
            assert row["category"] == "out_of_scope"
            assert row["evidence_status"] == "not_applicable"
            assert not evidence_ids
        else:
            assert row["evidence_status"] == "pending_review"
            assert evidence_ids
        for unit in row["relevant_evidence"]:
            expected_ids.add(unit["id"])
            check = evidence_checks[unit["id"]]
            assert check["question_id"] == question_id
            assert check["current_alternatives"] == unit["alternatives"]
            assert check["human_confirmation_status"] == "pending_review"
            assert check["source_checked_date"] == audit["source_checked_date"]
            assert check["official_sources"] and check["expected_claim"] and check["ambiguity"]
    assert set(evidence_checks) == expected_ids


def test_evidence_review_preserves_snapshot_quotes():
    audit = json.loads((ROOT / AUDIT).read_text(encoding="utf-8"))
    if shutil.which("git") is None:
        pytest.skip("Git is needed to read the preserved Phase 1 snapshot")
    original = subprocess.run(
        ["git", "show", f"{audit['prior_snapshot_commit']}:{DATASET.as_posix()}"],
        cwd=ROOT, capture_output=True, check=False,
    )
    if original.returncode:
        pytest.skip("Phase 1 snapshot is unavailable in this repository copy")

    original_text = original.stdout.decode("utf-8")
    assert hashlib.sha256(original.stdout).hexdigest() == audit["prior_dataset_sha256"]
    original_units = {
        unit["id"]: unit["alternatives"]
        for row in map(json.loads, original_text.splitlines())
        for unit in row["relevant_evidence"]
    }
    recorded_units = {
        row["evidence_id"]: row["original_alternatives"]
        for row in audit["evidence_checklist"]
        if row["original_alternatives"]
    }
    assert len(original_units) == audit["prior_evidence_count"] == 39
    assert recorded_units == original_units
