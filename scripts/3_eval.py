"""Run one isolated evaluation. Retrieval-only is the offline default."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.eval.datasets import select_dataset, validate_frozen_inputs
from src.eval.runner import (
    ExperimentConfig,
    capture_run_metadata,
    print_summary,
    run_experiment,
    save_report,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="运行独立的 RAG 评估并保存逐题证据。")
    parser.add_argument("--mode", choices=("retrieval", "generation"), default="retrieval",
                        help="retrieval 默认仅检索；generation 明确启用在线生成")
    parser.add_argument("--no-judge", action="store_true", help="生成模式只生成答案，跳过模型评审")
    parser.add_argument("--name", default="baseline", help="结果中显示的实验名")
    parser.add_argument("--split", choices=("development", "holdout"),
                        help="正式留出集必须使用人工批准并冻结的单一配置")
    parser.add_argument("--chunk-size", type=int, help="默认 300")
    parser.add_argument("--overlap", type=int, help="默认 50")
    parser.add_argument("--top-k", type=int, help="默认 4")
    args = parser.parse_args(argv)

    try:
        from src.config import settings

        eval_file = settings.eval_file
        reports_dir = None
        dataset = None
        if args.split == "holdout":
            if args.mode != "retrieval" or any(
                value is not None for value in (args.chunk_size, args.overlap, args.top_k)
            ):
                raise ValueError("正式留出集只接受冻结的纯检索配置")
            dataset = select_dataset("holdout", settings.project_root)
            eval_file = dataset.path
            validate_frozen_inputs(dataset, capture_run_metadata(eval_file))
            config = ExperimentConfig(args.name, **dataset.holdout_lock["approved_config"])
            reports_dir = settings.project_root / "outputs" / "phase2" / "holdout"
        else:
            if args.split == "development":
                eval_file = select_dataset("dev", settings.project_root).path
            elif any(path.name.casefold().startswith("holdout") for path in (eval_file, eval_file.resolve())):
                raise ValueError("留出集只能通过 --split holdout 的人工审核与冻结门槛评估")
            config = ExperimentConfig(
                args.name,
                300 if args.chunk_size is None else args.chunk_size,
                50 if args.overlap is None else args.overlap,
                4 if args.top_k is None else args.top_k,
            )
        report = run_experiment(
            config, use_judge=args.mode == "generation" and not args.no_judge, mode=args.mode,
            eval_file=eval_file, reports_dir=reports_dir,
        )
        if dataset is not None:
            validate_frozen_inputs(dataset, report.metadata)
            validate_frozen_inputs(dataset, capture_run_metadata(eval_file))
        path = save_report(report, reports_dir=reports_dir)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"评估未完成。{exc}", file=sys.stderr)
        return 1

    print_summary(report)
    print(f"评估产物已写入 {path.parent}")
    return int(report.has_errors)


if __name__ == "__main__":
    raise SystemExit(main())
