"""
Shared Ollama HTTP client — Google Cloud only (no local 127.0.0.1 default).
"""

from __future__ import annotations

import os
from typing import Any

OLLAMA_BASE = os.environ.get("OLLAMA_BASE_URL", "").strip().rstrip("/")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:7b")
OLLAMA_MODEL_EN = os.environ.get("OLLAMA_MODEL_EN", OLLAMA_MODEL)
OLLAMA_MODEL_SW = os.environ.get("OLLAMA_MODEL_SW", OLLAMA_MODEL)
OLLAMA_API_KEY = os.environ.get("OLLAMA_API_KEY", "").strip()
OLLAMA_KEEP_ALIVE = os.environ.get("OLLAMA_KEEP_ALIVE", "30m")
# num_predict=-1 = unlimited (slow on CPU). Default 512 balances speed and detail.
OLLAMA_NUM_PREDICT = int(os.environ.get("OLLAMA_NUM_PREDICT", "512"))
OLLAMA_NUM_CTX = int(os.environ.get("OLLAMA_NUM_CTX", "4096"))
OLLAMA_NUM_THREAD = int(os.environ.get("OLLAMA_NUM_THREAD", "0"))  # 0 = Ollama picks
OLLAMA_VISION_MODEL = os.environ.get("OLLAMA_VISION_MODEL", "qwen2.5vl:7b").strip()
OLLAMA_VISION_ENABLED = os.environ.get("OLLAMA_VISION_ENABLED", "1").strip().lower() in (
    "1",
    "true",
    "yes",
)
OLLAMA_SCAN_ADVICE_ENABLED = os.environ.get("OLLAMA_SCAN_ADVICE_ENABLED", "1").strip().lower() in (
    "1",
    "true",
    "yes",
)


def ollama_model_for_lang(lang: str) -> str:
    return OLLAMA_MODEL_SW if lang == "sw" else OLLAMA_MODEL_EN


def _ollama_options(
    *,
    num_predict: int | None = None,
    num_ctx: int | None = None,
    temperature: float | None = None,
) -> dict[str, Any]:
    opts: dict[str, Any] = {
        "num_predict": num_predict if num_predict is not None else OLLAMA_NUM_PREDICT,
        "num_ctx": num_ctx if num_ctx is not None else OLLAMA_NUM_CTX,
    }
    if temperature is not None:
        opts["temperature"] = temperature
    if OLLAMA_NUM_THREAD > 0:
        opts["num_thread"] = OLLAMA_NUM_THREAD
    return opts


def ollama_headers() -> dict[str, str]:
    if OLLAMA_API_KEY:
        return {"X-Ollama-Key": OLLAMA_API_KEY}
    return {}


def ollama_configured() -> bool:
    return bool(OLLAMA_BASE)


def ollama_available(timeout: float = 8.0) -> bool:
    if not ollama_configured():
        return False
    try:
        import httpx

        r = httpx.get(f"{OLLAMA_BASE}/api/tags", headers=ollama_headers(), timeout=timeout)
        return r.status_code == 200
    except Exception:
        return False


def ollama_installed_models(timeout: float = 8.0) -> set[str]:
    if not ollama_configured():
        return set()
    try:
        import httpx

        r = httpx.get(f"{OLLAMA_BASE}/api/tags", headers=ollama_headers(), timeout=timeout)
        if r.status_code != 200:
            return set()
        names: set[str] = set()
        for item in r.json().get("models", []):
            name = item.get("name", "")
            if name:
                names.add(name)
                if ":" not in name:
                    names.add(f"{name}:latest")
        return names
    except Exception:
        return set()


def _model_installed(model: str, installed: set[str]) -> bool:
    if not model:
        return False
    if model in installed:
        return True
    base = model.split(":")[0]
    return any(m.split(":")[0] == base for m in installed)


def ollama_vision_available(timeout: float = 8.0) -> bool:
    if not OLLAMA_VISION_ENABLED or not ollama_configured():
        return False
    installed = ollama_installed_models(timeout)
    return _model_installed(OLLAMA_VISION_MODEL, installed)


def ollama_generate_stream(
    prompt: str,
    lang: str = "en",
    *,
    num_predict: int | None = None,
    temperature: float = 0.35,
    timeout: float = 300.0,
):
    """Yield text tokens from Ollama as they are generated."""
    if not ollama_configured():
        return
    model = ollama_model_for_lang(lang)
    try:
        import json

        import httpx

        with httpx.stream(
            "POST",
            f"{OLLAMA_BASE}/api/generate",
            headers=ollama_headers(),
            json={
                "model": model,
                "prompt": prompt,
                "stream": True,
                "keep_alive": OLLAMA_KEEP_ALIVE,
                "options": _ollama_options(num_predict=num_predict, temperature=temperature),
            },
            timeout=timeout,
        ) as response:
            if response.status_code != 200:
                return
            for line in response.iter_lines():
                if not line:
                    continue
                data = json.loads(line)
                piece = data.get("response", "")
                if piece:
                    yield piece
                if data.get("done"):
                    break
    except Exception:
        return


def ollama_generate(
    prompt: str,
    lang: str = "en",
    *,
    num_predict: int | None = None,
    temperature: float = 0.35,
    timeout: float = 120.0,
) -> str | None:
    if not ollama_configured():
        return None
    model = ollama_model_for_lang(lang)
    try:
        import httpx

        r = httpx.post(
            f"{OLLAMA_BASE}/api/generate",
            headers=ollama_headers(),
            json={
                "model": model,
                "prompt": prompt,
                "stream": False,
                "keep_alive": OLLAMA_KEEP_ALIVE,
                "options": _ollama_options(num_predict=num_predict, temperature=temperature),
            },
            timeout=timeout,
        )
        if r.status_code == 200:
            return r.json().get("response", "").strip()
    except Exception:
        pass
    return None


def ollama_chat(
    messages: list[dict[str, Any]],
    *,
    model: str | None = None,
    num_predict: int = 400,
    temperature: float = 0.2,
    timeout: float = 180.0,
) -> str | None:
    if not ollama_configured():
        return None
    use_model = model or OLLAMA_VISION_MODEL
    try:
        import httpx

        r = httpx.post(
            f"{OLLAMA_BASE}/api/chat",
            headers=ollama_headers(),
            json={
                "model": use_model,
                "messages": messages,
                "stream": False,
                "keep_alive": OLLAMA_KEEP_ALIVE,
                "options": _ollama_options(num_predict=num_predict, temperature=temperature),
            },
            timeout=timeout,
        )
        if r.status_code == 200:
            message = r.json().get("message") or {}
            content = message.get("content", "")
            return content.strip() if content else None
    except Exception:
        pass
    return None
