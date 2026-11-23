from openai import OpenAI

from src.config import settings

_client: OpenAI | None = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        key = settings.deepseek_api_key.strip()
        placeholder = key.lower().replace("sk-", "").replace("-", "").replace("_", "")
        if not key or set(placeholder) <= {"x"} or placeholder in {"yourapikey", "changeme", "replaceme"}:
            raise RuntimeError("DEEPSEEK_API_KEY 未配置或仍为占位符；纯检索评估无需此配置")
        _client = OpenAI(
            api_key=key, base_url=settings.deepseek_base_url,
            timeout=settings.llm_timeout_sec, max_retries=2,
        )
    return _client


def chat(messages: list[dict], temperature: float = 0.2, model: str | None = None) -> str:
    options = {
        "model": model or settings.llm_model,
        "messages": messages,
        "max_tokens": settings.llm_max_tokens,
        "extra_body": {"thinking": {"type": settings.llm_thinking}},
    }
    if settings.llm_thinking == "disabled":
        options["temperature"] = temperature
    resp = get_client().chat.completions.create(**options)
    content = resp.choices[0].message.content
    if not content or not content.strip():
        raise RuntimeError("模型返回空答案")
    return content
