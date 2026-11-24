import json
from pathlib import Path

import pytest

from src.eval.metrics import evaluate_evidence


def test_evidence_rank_preserves_duplicate_document_positions():
    evidence = [
        {"id": "q.e1", "alternatives": [{"doc_id": "a.md", "quote": "具体规则"}]},
        {"id": "q.e2", "alternatives": [{"doc_id": "b.md", "quote": "第二个事实"}]},
    ]
    chunks = [
        {"doc_id": "a.md", "text": "同一文件中的无关内容"},
        {"doc_id": "other.md", "text": "具体规则"},
        {"doc_id": "a.md", "text": "实际的具体规则在这里"},
    ]

    assert evaluate_evidence(chunks, evidence) == {
        "recall": 0.5,
        "rr": 1 / 3,
        "hit": 1.0,
        "matched_evidence_ids": ["q.e1"],
    }


def test_alternative_quotes_count_as_one_evidence_unit():
    evidence = [{
        "id": "q.e1",
        "alternatives": [
            {"doc_id": "a.md", "quote": "第一种表述"},
            {"doc_id": "b.md", "quote": "一行\n另一行"},
        ],
    }]
    chunks = [
        {"doc_id": "b.md", "text": "一行\n\n  另一行"},
        {"doc_id": "a.md", "text": "第一种表述"},
    ]

    assert evaluate_evidence(chunks, evidence) == {
        "recall": 1.0,
        "rr": 1.0,
        "hit": 1.0,
        "matched_evidence_ids": ["q.e1"],
    }


def test_a_quote_split_across_chunks_is_not_a_hit():
    evidence = [{"id": "q.e1", "alternatives": [{"doc_id": "a.md", "quote": "第一行 第二行"}]}]
    chunks = [{"doc_id": "a.md", "text": "第一行"}, {"doc_id": "a.md", "text": "第二行"}]

    assert evaluate_evidence(chunks, evidence) == {
        "recall": 0.0,
        "rr": 0.0,
        "hit": 0.0,
        "matched_evidence_ids": [],
    }


def test_out_of_scope_evidence_metrics_are_undefined():
    assert evaluate_evidence([{"doc_id": "a.md", "text": "无关内容"}], []) == {
        "recall": None,
        "rr": None,
        "hit": None,
        "matched_evidence_ids": [],
    }


@pytest.mark.parametrize("filename", ["golden_qa.jsonl", "holdout_draft.jsonl"])
def test_current_evidence_points_to_exact_corpus_quotes(filename):
    data_dir = Path(__file__).resolve().parents[1] / "data"
    docs = {path.name: path.read_text(encoding="utf-8") for path in (data_dir / "docs").glob("*.md")}
    lines = (data_dir / "eval" / filename).read_text(encoding="utf-8").splitlines()
    evidence_ids = set()
    for line in lines:
        row = json.loads(line)
        out_of_scope = row["category"] == "out_of_scope"
        assert bool(row["relevant_evidence"]) == (not out_of_scope), row["id"]
        for unit in row["relevant_evidence"]:
            assert unit["id"] not in evidence_ids
            evidence_ids.add(unit["id"])
            assert unit["alternatives"], unit["id"]
            for alternative in unit["alternatives"]:
                assert alternative["doc_id"] in row["relevant_docs"], unit["id"]
                assert alternative["doc_id"] in docs, unit["id"]
                assert alternative["quote"].strip(), unit["id"]
                assert alternative["quote"] in docs[alternative["doc_id"]], unit["id"]
