"""Judge contract at the provider response boundary."""

import pytest

from src.eval import judge as judge_module


@pytest.mark.parametrize("response", [
    'not json',
    '{"accuracy": 8, "faithfulness": 4, "completeness": 5, "reason": "range"}',
    '{"accuracy": 3.9, "faithfulness": 4, "completeness": 5, "reason": "fraction"}',
    '{"accuracy": true, "faithfulness": 4, "completeness": 5, "reason": "boolean"}',
    '{"accuracy": "4", "faithfulness": 4, "completeness": 5, "reason": "string"}',
    '{"accuracy": 4, "faithfulness": 4, "completeness": 5, "reason": null}',
])
def test_invalid_judge_response_is_an_error(monkeypatch, response):
    monkeypatch.setattr(judge_module, "chat", lambda *args, **kwargs: response)
    with pytest.raises(ValueError):
        judge_module.judge("Question", "Gold", "Candidate", "Evidence")


def test_valid_judge_response_keeps_integer_scores(monkeypatch):
    monkeypatch.setattr(
        judge_module, "chat",
        lambda *args, **kwargs: '''{
            "accuracy": 4, "faithfulness": 5, "completeness": 3, "reason": "some detail missing"
        }'''.replace("\n", " "),
    )
    score = judge_module.judge("Question", "Gold", "Candidate", "Evidence")
    assert (score.accuracy, score.faithfulness, score.completeness, score.avg) == (4, 5, 3, 4)
    assert score.reason == "some detail missing"
