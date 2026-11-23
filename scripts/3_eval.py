"""Run one isolated evaluation. Retrieval-only is the offline default."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.eval.runner import ExperimentConfig, print_summary, run_experiment, save_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="运行独立的 RAG 评估并保存逐题证据。")
    parser.add_argument("--mode", choices=("retrieval", "generation"), default="retrieval",
                        help="retrieval 默认仅检索；generation 明确启用在线生成")
    parser.add_argument("--no-judge", action="store_true", help="生成模式只生成答案，跳过模型评审")
    parser.add_argument("--name", default="baseline", help="结果中显示的实验名")
    parser.add_argument("--chunk-size", type=int, default=300)
    parser.add_argument("--overlap", type=int, default=50)
    parser.add_argument("--top-k", type=int, default=4)
    args = parser.parse_args(argv)

    try:
        config = ExperimentConfig(args.name, args.chunk_size, args.overlap, args.top_k)
        report = run_experiment(
            config, use_judge=args.mode == "generation" and not args.no_judge, mode=args.mode,
        )
        path = save_report(report)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"评估未完成。{exc}", file=sys.stderr)
        return 1

    print_summary(report)
    print(f"评估产物已写入 {path.parent}")
    return int(report.has_errors)


if __name__ == "__main__":
    raise SystemExit(main())
