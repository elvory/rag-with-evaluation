"""Run one isolated evaluation. Retrieval-only is the offline default."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.eval.datasets import PHASE3_CONFIG, phase3_fingerprints, select_dataset, validate_frozen_inputs
from src.eval.runner import (
    ExperimentConfig,
    capture_run_metadata,
    print_summary,
    run_experiment,
    save_report,
    write_report_json,
)
from src.eval.suite import MODEL_ID, MODEL_REVISION, comparison_fingerprint, validate_run


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="运行独立的 RAG 评估并保存逐题证据。")
    parser.add_argument("--mode", choices=("retrieval", "generation"), default="retrieval",
                        help="retrieval 默认仅检索；generation 明确启用在线生成")
    parser.add_argument("--no-judge", action="store_true", help="生成模式只生成答案，跳过模型评审")
    parser.add_argument("--name", default="baseline", help="结果中显示的实验名")
    parser.add_argument("--split", choices=("development", "holdout"),
                        help="正式留出集必须使用人工批准并冻结的单一配置")
    parser.add_argument("--final", action="store_true",
                        help="按 300/50/4 重跑开发集，在 outputs/phase3/development 保存上下文统计")
    parser.add_argument("--chunk-size", type=int, help="默认 300")
    parser.add_argument("--overlap", type=int, help="默认 50")
    parser.add_argument("--top-k", type=int, help="默认 4")
    args = parser.parse_args(argv)

    try:
        from src.config import settings

        eval_file = settings.eval_file
        reports_dir = None
        dataset = None
        phase3 = args.final or args.split == "holdout"
        if args.final and args.split != "development":
            raise ValueError("--final 必须与 --split development 一起使用")
        if phase3:
            if args.mode != "retrieval" or any(
                value is not None for value in (args.chunk_size, args.overlap, args.top_k)
            ):
                raise ValueError("Phase 3 只接受固定 300/50/4 的纯检索配置")
            split = "holdout" if args.split == "holdout" else "dev"
            dataset = select_dataset(split, settings.project_root, require_phase3=True)
            eval_file = dataset.path
            config = ExperimentConfig(args.name, **PHASE3_CONFIG)
            reports_dir = settings.project_root / "outputs" / "phase3" / args.split
            metadata = capture_run_metadata(eval_file)
            if metadata["inputs"]["dataset"]["sha256"] != dataset.sha256:
                raise ValueError("Phase 3 数据集在读取期间发生变化")
            configured = metadata["embedding_configuration"]
            if (configured["model_id"], configured["revision"], configured["device"],
                configured["local_files_only"]) != (MODEL_ID, MODEL_REVISION, "cpu", True):
                raise ValueError("Phase 3 需要冻结的 BGE 模型、CPU 和 EMBED_LOCAL_FILES_ONLY=true")
            validate_frozen_inputs(dataset, metadata)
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
            include_context_sizes=phase3,
        )
        if phase3:
            try:
                expected_embedding = {
                    key: configured[key] for key in ("model_id", "revision", "device", "query_instruction", "normalized")
                } | {"embedding_dimension": 512, "max_seq_length": 512}
                fingerprint = comparison_fingerprint(metadata)
                validate_run(report, config, dataset, fingerprint, expected_embedding)
                validate_frozen_inputs(dataset, report.metadata)
                fresh_metadata = capture_run_metadata(eval_file)
                if (fingerprint != comparison_fingerprint(fresh_metadata)
                    or dataset != select_dataset(split, settings.project_root, require_phase3=True)):
                    raise RuntimeError("Phase 3 运行前后冻结输入发生变化")
                if report.retrieved_context is None:
                    raise RuntimeError("Phase 3 缺少检索上下文长度统计")
            except (OSError, RuntimeError, ValueError) as exc:
                record = reports_dir / report.run_id / "error.json"
                write_report_json(record, {"stage": "phase3_validation", "reason": str(exc),
                                            "run_id": report.run_id, "status_counts": report.status_counts})
                raise
            report.metadata["phase3"] = {
                "split": args.split,
                **phase3_fingerprints(report.metadata, PHASE3_CONFIG),
            }
            if dataset.holdout_lock is not None:
                report.metadata["phase3"].update(
                    holdout_lock_sha256=dataset.holdout_lock_sha256,
                    approval_sha256=dataset.holdout_lock["approval_sha256"],
                )
        path = save_report(report, reports_dir=reports_dir)
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"评估未完成。{exc}", file=sys.stderr)
        return 1

    print_summary(report)
    print(f"评估产物已写入 {path.parent}")
    return int(report.has_errors)


if __name__ == "__main__":
    raise SystemExit(main())
