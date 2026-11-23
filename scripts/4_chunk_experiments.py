"""Compare the fixed 200/300/400 character chunk matrix on development data."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.eval.suite import run_suite


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="运行分块大小单变量对比。")
    parser.add_argument("--split", choices=("development",), default="development",
                        help="对比仅使用开发集")
    parser.parse_args(argv)
    try:
        directory = run_suite()
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"分块对比未完成。{exc}", file=sys.stderr)
        return 1
    print(f"分块对比产物已写入 {directory}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
