import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
DATASET = Path("data/eval/golden_qa.jsonl")
AUDIT = DATASET.with_name("evidence_review.json")
DRAFT = DATASET.with_name("holdout_draft.jsonl")
REVIEW_CHANGES = DATASET.with_name("phase3a_review_changes.json")
PHASE2_COMMIT = "851124ec5ef3f5c7c68917bb5676fa11b064d151"


def _snapshot_bytes(commit: str, path: Path) -> bytes:
    if shutil.which("git") is None:
        pytest.skip("Git is needed to read the preserved snapshots")
    snapshot = subprocess.run(
        ["git", "show", f"{commit}:{path.as_posix()}"],
        cwd=ROOT, capture_output=True, check=False,
    )
    if snapshot.returncode:
        pytest.skip(f"Snapshot {commit[:7]} is unavailable in this repository copy")
    return snapshot.stdout


def _dataset_rows(data: bytes) -> dict:
    rows = [json.loads(line) for line in data.decode("utf-8").splitlines() if line.strip()]
    by_id = {row["id"]: row for row in rows}
    assert len(by_id) == len(rows)
    return by_id


def test_development_evidence_review_matches_phase2_snapshot():
    historical_dataset = _snapshot_bytes(PHASE2_COMMIT, DATASET)
    golden = _dataset_rows(historical_dataset)
    audit_text = (ROOT / AUDIT).read_text(encoding="utf-8")
    historical_audit = _snapshot_bytes(PHASE2_COMMIT, AUDIT).decode("utf-8").replace("\r\n", "\n")
    assert audit_text == historical_audit
    audit = json.loads(audit_text)
    question_checks = {row["question_id"]: row for row in audit["questions"]}
    evidence_checks = {row["evidence_id"]: row for row in audit["evidence_checklist"]}

    assert audit["dataset_role"] == "development"
    assert audit["human_confirmation_status"] == "pending_review"
    assert audit["current_dataset_sha256"] == hashlib.sha256(historical_dataset).hexdigest()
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
    original = _snapshot_bytes(audit["prior_snapshot_commit"], DATASET)
    assert hashlib.sha256(original).hexdigest() == audit["prior_dataset_sha256"]
    original_units = {
        unit["id"]: unit["alternatives"]
        for row in _dataset_rows(original).values()
        for unit in row["relevant_evidence"]
    }
    recorded_units = {
        row["evidence_id"]: row["original_alternatives"]
        for row in audit["evidence_checklist"]
        if row["original_alternatives"]
    }
    assert len(original_units) == audit["prior_evidence_count"] == 39
    assert recorded_units == original_units


def test_phase3a_change_log_records_full_row_diffs_and_review_scope():
    log = json.loads((ROOT / REVIEW_CHANGES).read_bytes())
    assert log["schema_version"] == 1
    assert log["base_commit"] == PHASE2_COMMIT
    assert log["human_approved_question_ids"] == ["q01", "q02"]
    assert set(log["human_scope_decision_ids"]) == {"q05", "q08", "h04", "h07"}

    current = {}
    for split, path in (("development", DATASET), ("holdout_draft", DRAFT)):
        before_bytes = _snapshot_bytes(PHASE2_COMMIT, path)
        after_bytes = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
        assert log["datasets"][split] == {
            "path": path.as_posix(),
            "before_sha256": hashlib.sha256(before_bytes).hexdigest(),
            "after_sha256": hashlib.sha256(after_bytes).hexdigest(),
        }
        before = _dataset_rows(before_bytes)
        after = _dataset_rows(after_bytes)
        current[split] = after
        assert list(before) == list(after)
        entries = log["changes"][split]
        edits = {entry["id"]: entry for entry in entries}
        assert len(edits) == len(entries)
        assert set(edits) == {qid for qid in before if before[qid] != after[qid]}
        for qid, edit in edits.items():
            assert edit["before"] == before[qid]
            assert edit["after"] == after[qid]
            assert edit["reason"]

    dev = current["development"]
    approved = set(log["human_approved_question_ids"])
    actual_approvals = {qid for qid, row in dev.items() if row["evidence_status"] == "human_approved"}
    assert actual_approvals == approved
    for qid, row in dev.items():
        if qid not in approved:
            expected = "not_applicable" if row["category"] == "out_of_scope" else "pending_review"
            assert row["evidence_status"] == expected, qid

    draft = current["holdout_draft"]
    for row in draft.values():
        assert row["review_status"] == "pending_review", row["id"]
        expected = "not_applicable" if row["category"] == "out_of_scope" else "pending_review"
        assert row["evidence_status"] == expected, row["id"]
    assert [unit["id"] for unit in draft["h07"]["relevant_evidence"]] == ["h07.e3"]
