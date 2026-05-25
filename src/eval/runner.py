"""评估编排：跑金标集 -> 算检索指标 -> LLM 评分 -> 汇总报告 + bad case dump。

支持 A/B：每个 ExperimentConfig 会触发一次重新 ingest（不同 chunk_size），
再以指定 top_k 跑评估，最后汇总到 reports/。
"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, asdict, field
from datetime import datetime
from pathlib import Path

from src.config import settings
from src.ingest import ingest
from src.rag import answer
from src.eval.judge import judge, JudgeScore
from src.eval.metrics import recall_at_k, precision_at_k, reciprocal_rank, mean


@dataclass
class ExperimentConfig:
    name: str
    chunk_size: int
    chunk_overlap: int
    top_k: int


@dataclass
class PerQuestionResult:
    qid: str
    question: str
    gold_answer: str
    candidate_answer: str
    relevant_docs: list[str]
    retrieved_docs: list[str]
    recall: float
    precision: float
    rr: float                # reciprocal rank
    judge: dict              # JudgeScore.__dict__
    category: str
    difficulty: str

    @property
    def judge_avg(self) -> float:
        return (self.judge["accuracy"] + self.judge["faithfulness"] + self.judge["completeness"]) / 3.0


@dataclass
class ExperimentReport:
    config: dict
    n_questions: int
    recall_mean: float
    precision_mean: float
    mrr: float
    accuracy_mean: float
    faithfulness_mean: float
    completeness_mean: float
    judge_avg_mean: float
    per_question: list[dict] = field(default_factory=list)
    bad_cases: list[dict] = field(default_factory=list)
    timestamp: str = ""
    duration_sec: float = 0.0


def load_golden(path: Path) -> list[dict]:
    out = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def run_experiment(cfg: ExperimentConfig, use_judge: bool = True) -> ExperimentReport:
    print(f"\n=== 实验: {cfg.name} (chunk={cfg.chunk_size}, overlap={cfg.chunk_overlap}, top_k={cfg.top_k}) ===")
    t0 = time.time()

    # 1. 用本实验的切片参数重建索引
    n_chunks = ingest(chunk_size=cfg.chunk_size, overlap=cfg.chunk_overlap)
    print(f"已重建索引，共 {n_chunks} 个 chunk")

    # 2. 遍历金标集
    golden = load_golden(settings.eval_file)
    per_q: list[PerQuestionResult] = []

    for i, item in enumerate(golden, 1):
        print(f"[{i}/{len(golden)}] {item['id']}: {item['question'][:30]}...")
        result = answer(item["question"], top_k=cfg.top_k)

        retrieved_docs = result.cited_doc_ids()
        relevant_docs = item["relevant_docs"]

        recall = recall_at_k(retrieved_docs, relevant_docs)
        precision = precision_at_k(retrieved_docs, relevant_docs)
        rr = reciprocal_rank(retrieved_docs, relevant_docs)

        if use_judge:
            context = "\n\n".join(c.text for c in result.retrieved)
            j = judge(item["question"], item["reference_answer"], result.answer, context)
        else:
            j = JudgeScore(accuracy=0, faithfulness=0, completeness=0, reason="(skipped)")

        per_q.append(PerQuestionResult(
            qid=item["id"],
            question=item["question"],
            gold_answer=item["reference_answer"],
            candidate_answer=result.answer,
            relevant_docs=relevant_docs,
            retrieved_docs=retrieved_docs,
            recall=recall,
            precision=precision,
            rr=rr,
            judge=asdict(j),
            category=item.get("category", ""),
            difficulty=item.get("difficulty", ""),
        ))

    # 3. 聚合
    recalls = [r.recall for r in per_q]
    precisions = [r.precision for r in per_q]
    rrs = [r.rr for r in per_q]
    accs = [r.judge["accuracy"] for r in per_q]
    faiths = [r.judge["faithfulness"] for r in per_q]
    comps = [r.judge["completeness"] for r in per_q]
    avgs = [r.judge_avg for r in per_q]

    # bad case：judge 平均 < 3 或 召回率 < 0.5（且非 out_of_scope）
    bad = []
    for r in per_q:
        is_oos = r.category == "out_of_scope"
        if r.judge_avg < 3.0 or (not is_oos and r.recall < 0.5):
            bad.append({
                "qid": r.qid,
                "question": r.question,
                "gold": r.gold_answer,
                "candidate": r.candidate_answer,
                "recall": r.recall,
                "judge": r.judge,
                "retrieved_docs": r.retrieved_docs,
                "relevant_docs": r.relevant_docs,
            })

    report = ExperimentReport(
        config=asdict(cfg),
        n_questions=len(per_q),
        recall_mean=mean(recalls),
        precision_mean=mean(precisions),
        mrr=mean(rrs),
        accuracy_mean=mean(accs),
        faithfulness_mean=mean(faiths),
        completeness_mean=mean(comps),
        judge_avg_mean=mean(avgs),
        per_question=[asdict(r) for r in per_q],
        bad_cases=bad,
        timestamp=datetime.now().isoformat(timespec="seconds"),
        duration_sec=round(time.time() - t0, 2),
    )
    return report


def save_report(report: ExperimentReport, name: str) -> Path:
    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    path = settings.reports_dir / f"{name}.json"
    path.write_text(json.dumps(asdict(report), ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def print_summary(report: ExperimentReport) -> None:
    print(f"\n--- {report.config['name']} 汇总 ---")
    print(f"题数:          {report.n_questions}")
    print(f"Recall@k:      {report.recall_mean:.3f}")
    print(f"Precision@k:   {report.precision_mean:.3f}")
    print(f"MRR:           {report.mrr:.3f}")
    print(f"准确性 (1~5):  {report.accuracy_mean:.2f}")
    print(f"忠实度 (1~5):  {report.faithfulness_mean:.2f}")
    print(f"完整性 (1~5):  {report.completeness_mean:.2f}")
    print(f"综合 (1~5):    {report.judge_avg_mean:.2f}")
    print(f"Bad cases:     {len(report.bad_cases)} / {report.n_questions}")
    print(f"耗时:          {report.duration_sec}s")


def compare_reports(reports: list[ExperimentReport]) -> str:
    """生成对比 markdown 表，方便贴到 README/面试时讲。"""
    header = "| 配置 | chunk_size | overlap | top_k | Recall | MRR | 准确性 | 忠实度 | 完整性 | 综合 | bad cases |\n"
    sep =    "|---|---|---|---|---|---|---|---|---|---|---|\n"
    rows = []
    for r in reports:
        c = r.config
        rows.append(
            f"| {c['name']} | {c['chunk_size']} | {c['chunk_overlap']} | {c['top_k']} | "
            f"{r.recall_mean:.3f} | {r.mrr:.3f} | {r.accuracy_mean:.2f} | "
            f"{r.faithfulness_mean:.2f} | {r.completeness_mean:.2f} | {r.judge_avg_mean:.2f} | "
            f"{len(r.bad_cases)} |"
        )
    return header + sep + "\n".join(rows)
