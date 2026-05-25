"""检索指标的单元测试。
体现"评估代码本身也要被测"，工程严谨度的小细节，面试可以提一句。"""
import math

from src.eval.metrics import recall_at_k, precision_at_k, reciprocal_rank, mean


def test_recall_full_hit():
    assert recall_at_k(["a.md", "b.md"], ["a.md"]) == 1.0


def test_recall_miss():
    assert recall_at_k(["x.md"], ["a.md"]) == 0.0


def test_recall_partial():
    assert recall_at_k(["a.md", "x.md"], ["a.md", "b.md"]) == 0.5


def test_recall_no_relevant_returns_nan():
    assert math.isnan(recall_at_k(["a.md"], []))


def test_precision():
    assert precision_at_k(["a.md", "x.md", "y.md"], ["a.md"]) == 1 / 3


def test_reciprocal_rank_first():
    assert reciprocal_rank(["a.md", "b.md"], ["a.md"]) == 1.0


def test_reciprocal_rank_second():
    assert reciprocal_rank(["x.md", "a.md"], ["a.md"]) == 0.5


def test_reciprocal_rank_miss():
    assert reciprocal_rank(["x.md"], ["a.md"]) == 0.0


def test_mean_filters_nan():
    assert mean([1.0, 2.0, float("nan")]) == 1.5
