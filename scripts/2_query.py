"""交互式问答：命令行 REPL。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.rag import answer


def main():
    print("RAG 问答（输入 quit 退出）")
    while True:
        try:
            q = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not q:
            continue
        if q.lower() in {"quit", "exit", "q"}:
            break

        res = answer(q)
        print("\n=== 答案 ===")
        print(res.answer)
        print("\n=== 检索来源 ===")
        for c in res.retrieved:
            print(f"- {c.doc_id} (score={c.score:.3f})")


if __name__ == "__main__":
    main()
