"""LLM-as-Judge：用 LLM 给答案打分。

打三个维度：
- accuracy: 答案和参考答案在事实上是否一致（1~5）
- faithfulness: 答案是否完全基于检索到的资料（无幻觉）（1~5）
- completeness: 是否回答了问题的全部要点（1~5）

只接受符合约定的评分。解析失败与模型调用失败由编排层单独记录。
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass

from src.llm import chat


JUDGE_SYSTEM = """你是一名严格、客观的 RAG 答案质量评审。
你会拿到：用户问题、参考答案（gold）、被评的答案（candidate）、以及检索到的上下文（context）。
请从以下三个维度评分，每项 1~5（5 最好）：
- accuracy：candidate 与 gold 在事实上的一致程度。candidate 表达可不同，事实必须一致。
- faithfulness：candidate 是否完全可以从 context 推导得到（没有 context 之外的发挥/幻觉）。
- completeness：candidate 是否覆盖了 gold 中的全部关键要点。

特殊规则：如果 gold 是"根据提供资料无法回答"这一类拒答，candidate 也应明确拒答；
否则 accuracy 和 faithfulness 都判 1 分。

输出严格的 JSON，格式：
{"reason": "（不超过 80 字的中文说明）", "accuracy": int, "faithfulness": int, "completeness": int}
不要输出多余文字、Markdown 或 ```json 围栏。"""


@dataclass
class JudgeScore:
    accuracy: int
    faithfulness: int
    completeness: int
    reason: str

    @property
    def avg(self) -> float:
        return (self.accuracy + self.faithfulness + self.completeness) / 3.0


class JudgeResponseError(ValueError):
    """The provider response does not conform to the score schema."""


def _parse_score(raw: str) -> JudgeScore:
    raw = raw.strip()
    if quoted := re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", raw, flags=re.IGNORECASE | re.DOTALL):
        raw = quoted.group(1)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise JudgeResponseError("评审响应不是合法 JSON") from exc

    dimensions = ("accuracy", "faithfulness", "completeness")
    if not isinstance(data, dict) or set(data) != {*dimensions, "reason"}:
        raise JudgeResponseError("评审响应字段不符合约定")
    for name in dimensions:
        value = data[name]
        if type(value) is not int or not 1 <= value <= 5:
            raise JudgeResponseError(f"评审 {name} 必须是 1 到 5 的整数")
    if not isinstance(data["reason"], str) or not data["reason"].strip():
        raise JudgeResponseError("评审 reason 必须是非空字符串")
    return JudgeScore(**data)


def judge(question: str, gold_answer: str, candidate_answer: str, context: str) -> JudgeScore:
    user = (
        f"【用户问题】\n{question}\n\n"
        f"【参考答案 gold】\n{gold_answer}\n\n"
        f"【被评答案 candidate】\n{candidate_answer}\n\n"
        f"【检索到的 context】\n{context if context else '（空）'}"
    )
    raw = chat(
        [{"role": "system", "content": JUDGE_SYSTEM}, {"role": "user", "content": user}],
        temperature=0.0,
    )
    return _parse_score(raw)
