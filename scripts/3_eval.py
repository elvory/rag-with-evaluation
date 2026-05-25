"""跑 A/B 评估：默认 3 个实验配置（小/中/大 chunk）。

每个实验会重建索引，跑完金标集，输出 reports/<name>.json，
最后打印对比表（也写到 reports/compare.md）。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import settings
from src.eval.runner import (
    ExperimentConfig,
    compare_reports,
    print_summary,
    run_experiment,
    save_report,
)


EXPERIMENTS = [
    ExperimentConfig(name="small_chunk",  chunk_size=200, chunk_overlap=30, top_k=4),
    ExperimentConfig(name="medium_chunk", chunk_size=400, chunk_overlap=50, top_k=4),
    ExperimentConfig(name="large_chunk",  chunk_size=800, chunk_overlap=80, top_k=4),
    # 想加更多对比可继续加，比如固定 chunk_size 变 top_k：
    # ExperimentConfig(name="topk_2", chunk_size=400, chunk_overlap=50, top_k=2),
    # ExperimentConfig(name="topk_8", chunk_size=400, chunk_overlap=50, top_k=8),
]


def main():
    reports = []
    for cfg in EXPERIMENTS:
        rep = run_experiment(cfg, use_judge=True)
        save_report(rep, cfg.name)
        print_summary(rep)
        reports.append(rep)

    table = compare_reports(reports)
    print("\n=== A/B 对比 ===\n")
    print(table)

    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    (settings.reports_dir / "compare.md").write_text(table, encoding="utf-8")
    print(f"\n对比表已写入 {settings.reports_dir / 'compare.md'}")


if __name__ == "__main__":
    main()
