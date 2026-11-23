from types import SimpleNamespace

import numpy as np
import pytest

from src import ingest as module
from src import retriever
from src import llm
from src.config import settings


def test_ingest_existing_data_refused_before_model(monkeypatch):
    class Existing:
        def count(self):
            return 1
        def delete(self, **kwargs):
            pytest.fail("Existing index must never be deleted")
        def add(self, **kwargs):
            pytest.fail("Existing index must never be changed")
    monkeypatch.setattr(module, "get_chroma", lambda *a, **k: Existing())
    monkeypatch.setattr(module, "get_embedder", lambda: pytest.fail("Must reject before model loading"))
    with pytest.raises(FileExistsError):
        module.ingest()


def test_embedding_failure_never_deletes_or_adds(monkeypatch, tmp_path):
    class Empty:
        def count(self):
            return 0
        def add(self, **kwargs):
            pytest.fail("No write on failed encoding")
    def fail(*args, **kwargs):
        raise RuntimeError("encoding failed")
    monkeypatch.setattr(module, "get_chroma", lambda *a, **k: Empty())
    monkeypatch.setattr(module, "get_embedder", lambda: SimpleNamespace(encode=fail))
    monkeypatch.setattr(module, "make_chunks", lambda *a: [module.Chunk("id", "doc.md", "text", 0)])
    with pytest.raises(RuntimeError, match="encoding failed"):
        module.ingest(chroma_dir=tmp_path / "experiment")


def test_retrieve_preserves_duplicate_sources_and_limits_k(monkeypatch, tmp_path):
    captured = {}
    class Collection:
        def count(self):
            return 3
        def query(self, **kwargs):
            captured.update(kwargs)
            return {"ids": [["1", "2", "3"]], "documents": [["x", "y", "z"]],
                    "metadatas": [[{"doc_id": "a"}, {"doc_id": "a"}, {"doc_id": "b"}]],
                    "distances": [[0.1, 0.2, 0.3]]}
    def get_collection(*args, **kwargs):
        assert kwargs["chroma_dir"] == tmp_path
        assert kwargs["create"] is False
        return Collection()
    monkeypatch.setattr(retriever, "get_chroma", get_collection)
    monkeypatch.setattr(retriever, "get_embedder", lambda: SimpleNamespace(encode=lambda *a, **k: np.array([[1.0]])))
    chunks = retriever.retrieve("query", top_k=4, chroma_dir=tmp_path)
    assert [c.doc_id for c in chunks] == ["a", "a", "b"]
    assert captured["n_results"] == 3


def test_empty_index_skips_embedding(monkeypatch):
    monkeypatch.setattr(retriever, "get_chroma", lambda *a, **k: SimpleNamespace(count=lambda: 0))
    monkeypatch.setattr(retriever, "get_embedder", lambda: pytest.fail("Empty index should not encode"))
    assert retriever.retrieve("question") == []


@pytest.mark.parametrize("key", ["", "   ", "sk-xxxxxxxx", "YOUR_API_KEY", "changeme"])
def test_placeholder_key_rejected_without_network(monkeypatch, key):
    monkeypatch.setattr(llm, "_client", None)
    monkeypatch.setattr(settings, "deepseek_api_key", key)
    monkeypatch.setattr(llm, "OpenAI", lambda **kwargs: pytest.fail("No HTTP client for placeholder"))
    with pytest.raises(RuntimeError, match="API_KEY"):
        llm.get_client()


@pytest.mark.parametrize("mode", ["disabled", "enabled"])
def test_explicit_thinking_and_token_limit(monkeypatch, mode):
    captured = {}
    def create(**kwargs):
        captured.update(kwargs)
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="ok"))])
    monkeypatch.setattr(settings, "llm_thinking", mode)
    monkeypatch.setattr(llm, "get_client", lambda: SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create))))
    assert llm.chat([{"role": "user", "content": "hi"}]) == "ok"
    assert captured["extra_body"] == {"thinking": {"type": mode}}
    assert captured["model"] == "deepseek-flash"
    assert captured["max_tokens"] == settings.llm_max_tokens
    assert ("temperature" in captured) == (mode == "disabled")


def test_real_chroma_isolation_and_existing_data_survive(monkeypatch, tmp_path):
    daily = tmp_path / "daily"
    experiment = tmp_path / "experiment"
    daily_collection = module.get_chroma(chroma_dir=daily)
    daily_collection.add(ids=["sentinel"], embeddings=[[1.0, 0.0]], documents=["Keep this user data"], metadatas=[{"doc_id": "user.md"}])
    before = daily_collection.get(include=["documents", "metadatas", "embeddings"])
    monkeypatch.setattr(settings, "chroma_dir", daily)
    monkeypatch.setattr(module, "make_chunks", lambda *a: [module.Chunk("new", "doc.md", "new evidence", 0)])
    monkeypatch.setattr(module, "get_embedder", lambda: SimpleNamespace(encode=lambda *a, **k: np.array([[0.0, 1.0]])))
    assert module.ingest(chroma_dir=experiment) == 1
    with pytest.raises(FileExistsError):
        module.ingest()
    after = daily_collection.get(include=["documents", "metadatas", "embeddings"])
    assert before["ids"] == after["ids"] == ["sentinel"]
    assert before["documents"] == after["documents"] == ["Keep this user data"]
    assert before["metadatas"] == after["metadatas"]
    np.testing.assert_array_equal(before["embeddings"], after["embeddings"])
    assert module.get_chroma(chroma_dir=experiment).get()["ids"] == ["new"]
