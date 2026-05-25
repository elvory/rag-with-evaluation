"""一键入库：用 .env 里的默认参数把 data/docs 全部切片入库。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import settings
from src.ingest import ingest


def main():
    print(f"chunk_size={settings.chunk_size}, overlap={settings.chunk_overlap}")
    n = ingest()
    print(f"已入库 {n} 个 chunk，存放于 {settings.chroma_dir}")


if __name__ == "__main__":
    main()
