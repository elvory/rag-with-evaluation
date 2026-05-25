from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    llm_model: str = "deepseek-chat"

    embed_model: str = "BAAI/bge-small-zh-v1.5"

    chunk_size: int = 300
    chunk_overlap: int = 50
    top_k: int = 4

    project_root: Path = Path(__file__).resolve().parent.parent
    docs_dir: Path = project_root / "data" / "docs"
    eval_file: Path = project_root / "data" / "eval" / "golden_qa.jsonl"
    chroma_dir: Path = project_root / "chroma_db"
    reports_dir: Path = project_root / "reports"


settings = Settings()
