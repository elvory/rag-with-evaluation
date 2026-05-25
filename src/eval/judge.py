"""LLM-as-Judge：用 LLM 给答案打分。

打三个维度：
- accuracy: 答案和参考答案在事实上是否一致（1~5）
- faithfulness: 答案是否完全基于检索到的资料（无幻觉）（1~5）
- completeness: 是否回答了问题的全部要点（1~5）

返回结构化 JSON，便于后续聚合。判分提示词刻意要求模型先给出 reason 再给 score，
利用"先解释再下结论"的提示工程技巧降低随意打分。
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


def _parse_json(raw: str) -> dict:
    raw = raw.strip()
    # 防御性：去掉可能出现的代码围栏
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw)
    return json.loads(raw)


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
    try:
        data = _parse_json(raw)
        return JudgeScore(
            accuracy=int(data["accuracy"]),
            faithfulness=int(data["faithfulness"]),
            completeness=int(data["completeness"]),
            reason=str(data.get("reason", "")),
        )
    except Exception as e:
        # 评审失败不应阻塞整个评估流程，记 0 分并把原文写进 reason
        return JudgeScore(accuracy=0, faithfulness=0, completeness=0, reason=f"[JUDGE_PARSE_ERROR] {e}: {raw[:200]}")
