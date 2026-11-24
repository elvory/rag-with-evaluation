"""Select the fixed development set or an explicitly reviewed and frozen holdout."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from src.eval.runner import load_golden


CHUNK_SIZES = (200, 300, 400)
PHASE3_CONFIG = {"chunk_size": 300, "chunk_overlap": 50, "top_k": 4}
_PHASE3_HASHES = ("draft_sha256", "approval_sha256", "source_sha256", "runtime_sha256", "config_sha256")


@dataclass(frozen=True)
class EvaluationDataset:
    split: str
    path: Path
    sha256: str
    questions: tuple[tuple[str, str, str], ...]
    n_in_scope: int
    n_with_evidence: int
    n_evidence_units: int
    holdout_lock: dict | None = None
    holdout_lock_sha256: str | None = None


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json_sha256(value: dict) -> str:
    return _sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                              allow_nan=False).encode("utf-8"))


def phase3_fingerprints(metadata: dict, approved_config: dict) -> dict:
    """Hash the effective execution inputs using the freeze plan's canonical JSON."""
    return {
        "source_sha256": metadata["git"]["source_sha256"],
        "runtime_sha256": _json_sha256(metadata["runtime"]),
        "config_sha256": _json_sha256({
            "approved_config": approved_config,
            "embedding_configuration": metadata["embedding_configuration"],
            "mode": "retrieval",
            "metrics_sha256": metadata["git"]["source_files"].get("src/eval/metrics.py"),
        }),
    }


def _read_frozen_manifest(data: bytes, digest: str, rows: list[dict], *, require_phase3: bool) -> dict:
    try:
        lock = json.loads(data)
    except json.JSONDecodeError as exc:
        raise ValueError("正式留出集冻结清单不是合法 JSON") from exc
    if not isinstance(lock, dict) or lock.get("schema_version") not in (1, 2):
        raise ValueError("正式留出集冻结清单版本无效")
    phase3 = lock["schema_version"] == 2
    if require_phase3 and not phase3:
        raise ValueError("正式留出评估需要 Phase 3 冻结清单（schema_version=2）")
    if lock.get("dataset_sha256") != digest:
        raise ValueError("正式留出集与冻结 SHA-256 不一致")
    if lock.get("approved_ids") != [row["id"] for row in rows]:
        raise ValueError("正式留出集与冻结清单的人工批准 ID 不一致")
    required_hashes = ("corpus_sha256", "metrics_sha256") + (_PHASE3_HASHES if phase3 else ())
    for key in required_hashes:
        value = lock.get(key)
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
            raise ValueError(f"正式留出集冻结清单缺少有效 {key}")
    embedding = lock.get("embedding")
    if not isinstance(embedding, dict) or set(embedding) != {"model_id", "revision", "distance"}:
        raise ValueError("正式留出集冻结清单必须固定模型、修订版本和距离")
    config = lock.get("approved_config")
    if (
        not isinstance(config, dict)
        or set(config) != {"chunk_size", "chunk_overlap", "top_k"}
        or any(type(value) is not int for value in config.values())
        or config["chunk_size"] not in CHUNK_SIZES
        or config["chunk_overlap"] != 50
        or config["top_k"] != 4
    ):
        raise ValueError("正式留出集冻结清单必须固定一个预选分块配置（200/300/400，overlap=50，K=4）")
    if phase3:
        if config != PHASE3_CONFIG:
            raise ValueError("Phase 3 正式留出集必须固定 300/50/4")
        commit = lock.get("source_commit")
        if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
            raise ValueError("Phase 3 冻结清单缺少有效的 source_commit")
        if lock.get("embedding_runtime") != {"embedding_dimension": 512, "max_seq_length": 512}:
            raise ValueError("Phase 3 冻结清单缺少有效的 BGE 向量维数和输入长度")
    return lock


def _check_approval(directory: Path, lock: dict, rows: list[dict]) -> None:
    draft = directory / "holdout_draft.jsonl"
    approval = (directory / "holdout_approval.json").read_bytes()
    if _sha256(draft.read_bytes()) != lock["draft_sha256"] or _sha256(approval) != lock["approval_sha256"]:
        raise ValueError("留出集草稿或人工批准记录的 SHA-256 与冻结清单不一致")
    record = json.loads(approval)
    expected = {
        "draft_sha256": lock["draft_sha256"],
        "approved_ids": lock["approved_ids"],
        "evidence_ids": [unit["id"] for row in rows for unit in row["relevant_evidence"]],
        "out_of_scope_ids": [row["id"] for row in rows if row["category"] == "out_of_scope"],
    }
    if not isinstance(record, dict) or any(record.get(key) != value for key, value in expected.items()):
        raise ValueError("人工批准记录与正式留出集的题目、证据或语料外判定不一致")
    if any(not isinstance(record.get(key), str) or not record[key].strip()
           for key in ("reviewer", "approved_at", "decision")):
        raise ValueError("人工批准记录缺少审核人、时间或明确决定")
    approved_rows = load_golden(draft)
    for row in approved_rows:
        row["review_status"] = "human_approved"
        if row["category"] != "out_of_scope":
            row["evidence_status"] = "human_approved"
    if rows != approved_rows:
        raise ValueError("正式留出集与获批草稿的题面、答案或证据不同")


def _check_source_commit(root: Path, commit: str) -> None:
    try:
        check = subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", commit, "HEAD"],
                               capture_output=True, timeout=5, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError("无法验证 Phase 3 冻结清单的执行代码提交") from exc
    if check.returncode:
        raise ValueError("Phase 3 冻结清单的执行代码提交不在当前 Git 历史中")


def validate_frozen_inputs(dataset: EvaluationDataset, metadata: dict) -> None:
    lock = dataset.holdout_lock
    if lock is None:
        return
    embedding = {key: metadata["embedding_configuration"][key] for key in lock["embedding"]}
    actual = {
        "dataset_sha256": metadata["inputs"]["dataset"]["sha256"],
        "corpus_sha256": metadata["inputs"]["corpus_sha256"],
        "metrics_sha256": metadata["git"]["source_files"].get("src/eval/metrics.py"),
        "embedding": embedding,
    }
    if lock["schema_version"] == 2:
        actual.update(phase3_fingerprints(metadata, lock["approved_config"]))
    resolved_embedding = metadata.get("embedding")
    if resolved_embedding is not None and any(
        resolved_embedding.get(key) != embedding[key] for key in ("model_id", "revision")
    ):
        raise ValueError("正式留出集实际加载的模型及版本与冻结参数不一致")
    if lock["schema_version"] == 2 and resolved_embedding is not None:
        expected = {**lock["embedding_runtime"], **{
            key: metadata["embedding_configuration"][key] for key in ("device", "query_instruction", "normalized")
        }}
        if any(resolved_embedding.get(key) != value for key, value in expected.items()):
            raise ValueError("正式留出集实际 BGE 运行配置与冻结参数不一致")
    for key, observed in actual.items():
        if lock[key] != observed:
            raise ValueError(f"正式留出集冻结参数 {key} 与当前环境不一致")


def select_dataset(
    split: Literal["dev", "holdout"], project_root: Path, *, require_phase3: bool = False,
) -> EvaluationDataset:
    directory = project_root / "data" / "eval"
    dev = directory / "golden_qa.jsonl"
    if split == "dev":
        path = dev
    elif split == "holdout":
        path = directory / "holdout_frozen.jsonl"
        manifest = directory / "holdout_frozen.lock.json"
        if not path.is_file() or not manifest.is_file():
            raise ValueError("正式留出集未冻结。请先完成人工审核和 SHA-256 冻结")
    else:
        raise ValueError(f"未知数据划分 {split!r}")

    digest = _sha256(path.read_bytes())
    rows = load_golden(path)
    ids = [row["id"] for row in rows]
    if split == "dev" and ids != [f"q{number:02}" for number in range(1, 26)]:
        raise ValueError("dev 必须按原顺序包含 q01 至 q25")
    if split == "holdout" and not 8 <= len(rows) <= 12:
        raise ValueError(f"holdout 应有 8 至 12 题，实际有 {len(rows)} 题")
    in_scope = [row for row in rows if row.get("category") != "out_of_scope"]
    if any(not row.get("relevant_evidence") for row in in_scope):
        raise ValueError(f"{split} 的范围内题目均须提供逐项证据")
    holdout_lock = None
    holdout_lock_sha256 = None
    if split == "dev" and len(in_scope) != 24:
        raise ValueError("dev 应包含原始的 24 道范围内题和 1 道范围外题")
    if split == "holdout":
        for row in rows:
            expected_status = (
                "not_applicable" if row.get("category") == "out_of_scope" else "human_approved"
            )
            if row.get("review_status") != "human_approved" or row.get("evidence_status") != expected_status:
                raise ValueError(f"{row['id']} 缺少完整的人工复核状态")
        dev_rows = load_golden(dev)
        dev_ids = {row["id"] for row in dev_rows}
        dev_questions = {"".join(row["question"].split()).casefold() for row in dev_rows}
        if any(row["id"] in dev_ids or "".join(row["question"].split()).casefold() in dev_questions
               for row in rows):
            raise ValueError("正式留出集与开发集含重复 ID 或问题")
        manifest_bytes = manifest.read_bytes()
        holdout_lock = _read_frozen_manifest(manifest_bytes, digest, rows, require_phase3=require_phase3)
        holdout_lock_sha256 = _sha256(manifest_bytes)
        if holdout_lock["schema_version"] == 2:
            _check_approval(directory, holdout_lock, rows)
            _check_source_commit(project_root, holdout_lock["source_commit"])

    return EvaluationDataset(
        split=split, path=path, sha256=digest,
        questions=tuple((row["id"], row["question"], row.get("category", "")) for row in rows),
        n_in_scope=len(in_scope), n_with_evidence=len(in_scope),
        n_evidence_units=sum(len(row["relevant_evidence"]) for row in in_scope),
        holdout_lock=holdout_lock,
        holdout_lock_sha256=holdout_lock_sha256,
    )
