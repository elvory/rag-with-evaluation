from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env", env_file_encoding="utf-8", extra="ignore"
    )

    deepseek_api_key: str = Field(default="", repr=False)
    deepseek_base_url: str = "https://api.deepseek.com"
    llm_model: str = "deepseek-flash"
    llm_thinking: Literal["enabled", "disabled"] = "disabled"
    llm_timeout_sec: float = Field(default=60.0, gt=0)
    llm_max_tokens: int = Field(default=2048, gt=0)

    embed_model: str = "BAAI/bge-small-zh-v1.5"
    embed_revision: str = "7999e1d3359715c523056ef9478215996d62a620"
    embed_device: str = "cpu"
    embed_local_files_only: bool = False

    chunk_size: int = Field(default=300, gt=0)
    chunk_overlap: int = Field(default=50, ge=0)
    top_k: int = Field(default=4, gt=0)

    project_root: Path = PROJECT_ROOT
    docs_dir: Path = PROJECT_ROOT / "data" / "docs"
    eval_file: Path = PROJECT_ROOT / "data" / "eval" / "golden_qa.jsonl"
    chroma_dir: Path = PROJECT_ROOT / "chroma_db"
    eval_indexes_dir: Path = PROJECT_ROOT / ".eval_indexes"
    reports_dir: Path = PROJECT_ROOT / "outputs" / "baseline"


settings = Settings()
