"""
Shared Ollama HTTP client with automatic localhost / configured URL fallback.
"""

from __future__ import annotations

import os
from typing import Any

LOCAL_OLLAMA = "http://127.0.0.1:11434"
CONFIGURED_BASE = os.environ.get("OLLAMA_BASE_URL", "").strip().rstrip("/")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5:7b")
OLLAMA_MODEL_EN = os.environ.get("OLLAMA_MODEL_EN", OLLAMA_MODEL)
OLLAMA_MODEL_SW = os.environ.get("OLLAMA_MODEL_SW", OLLAMA_MODEL)
OLLAMA_API_KEY = os.environ.get("OLLAMA_API_KEY", "").strip()
OLLAMA_KEEP_ALIVE = os.environ.get("OLLAMA_KEEP_ALIVE", "30m")
OLLAMA_NUM_PREDICT = int(os.environ.get("OLLAMA_NUM_PREDICT", "512"))
OLLAMA_NUM_CTX = int(os.environ.get("OLLAMA_NUM_CTX", "4096"))
OLLAMA_NUM_THREAD = int(os.environ.get("OLLAMA_NUM_THREAD", "0"))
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

# Backward-compatible alias used elsewhere in the codebase.
OLLAMA_BASE = CONFIGURED_BASE or LOCAL_OLLAMA

_active_base: str | None = None
_active_use_key: bool = False


def _is_local_base(base: str) -> bool:
    lowered = base.lower()
    return lowered.startswith("http://127.0.0.1") or lowered.startswith("http://localhost")


def _ollama_base_candidates() -> list[tuple[str, bool]]:
    """(base_url, send_api_key) pairs — local direct connection first."""
    candidates: list[tuple[str, bool]] = []
    seen: set[str] = set()

    def add(base: str, use_key: bool) -> None:
        base = base.rstrip("/")
        if not base or base in seen:
            return
        seen.add(base)
        candidates.append((base, use_key))

    add(LOCAL_OLLAMA, False)
    if CONFIGURED_BASE:
        use_key = bool(OLLAMA_API_KEY) and not _is_local_base(CONFIGURED_BASE)
        add(CONFIGURED_BASE, use_key)
    return candidates


def _headers(use_key: bool) -> dict[str, str]:
    if use_key and OLLAMA_API_KEY:
        return {"X-Ollama-Key": OLLAMA_API_KEY}
    return {}


def _ping_base(base: str, use_key: bool, timeout: float) -> bool:
    try:
        import httpx

        r = httpx.get(f"{base}/api/tags", headers=_headers(use_key), timeout=timeout)
        return r.status_code == 200
    except Exception:
        return False


def resolve_ollama_base(*, force_check: bool = False, timeout: float = 8.0) -> tuple[str | None, bool]:
    """Return a working Ollama base URL and whether API key auth is required."""
    global _active_base, _active_use_key

    if _active_base and not force_check:
        if _ping_base(_active_base, _active_use_key, timeout=min(timeout, 4.0)):
            return _active_base, _active_use_key
        _active_base = None

    for base, use_key in _ollama_base_candidates():
        if _ping_base(base, use_key, timeout):
            _active_base = base
            _active_use_key = use_key
            return base, use_key

    _active_base = None
    _active_use_key = False
    return None, False


def get_ollama_status(timeout: float = 8.0) -> dict[str, Any]:
    base, use_key = resolve_ollama_base(force_check=True, timeout=timeout)
    models: list[str] = []
    if base:
        try:
            import httpx

            r = httpx.get(f"{base}/api/tags", headers=_headers(use_key), timeout=timeout)
            if r.status_code == 200:
                models = [m.get("name", "") for m in r.json().get("models", []) if m.get("name")]
        except Exception:
            pass
    return {
        "reachable": base is not None,
        "active_base": base or "",
        "configured_base": CONFIGURED_BASE or LOCAL_OLLAMA,
        "uses_api_key": use_key,
        "models": models,
        "model_en": OLLAMA_MODEL_EN,
        "model_sw": OLLAMA_MODEL_SW,
    }


def ollama_model_for_lang(lang: str) -> str:
    return OLLAMA_MODEL_SW if lang == "sw" else OLLAMA_MODEL_EN


def ollama_headers() -> dict[str, str]:
    base, use_key = resolve_ollama_base()
    if base:
        return _headers(use_key)
    return _headers(bool(OLLAMA_API_KEY))


def ollama_configured() -> bool:
    return bool(_ollama_base_candidates())


def ollama_available(timeout: float = 8.0) -> bool:
    base, _ = resolve_ollama_base(timeout=timeout)
    return base is not None


def ollama_installed_models(timeout: float = 8.0) -> set[str]:
    base, use_key = resolve_ollama_base(timeout=timeout)
    if not base:
        return set()
    try:
        import httpx

        r = httpx.get(f"{base}/api/tags", headers=_headers(use_key), timeout=timeout)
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
    base, use_key = resolve_ollama_base(force_check=True, timeout=min(timeout, 10.0))
    if not base:
        return
    model = ollama_model_for_lang(lang)
    try:
        import json

        import httpx

        with httpx.stream(
            "POST",
            f"{base}/api/generate",
            headers=_headers(use_key),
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
                resolve_ollama_base(force_check=True)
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
        resolve_ollama_base(force_check=True)
        return


def ollama_generate(
    prompt: str,
    lang: str = "en",
    *,
    num_predict: int | None = None,
    temperature: float = 0.35,
    timeout: float = 120.0,
) -> str | None:
    base, use_key = resolve_ollama_base(force_check=True, timeout=min(timeout, 10.0))
    if not base:
        return None
    model = ollama_model_for_lang(lang)
    try:
        import httpx

        r = httpx.post(
            f"{base}/api/generate",
            headers=_headers(use_key),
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
        resolve_ollama_base(force_check=True)
    except Exception:
        resolve_ollama_base(force_check=True)
    return None


def ollama_chat(
    messages: list[dict[str, Any]],
    *,
    model: str | None = None,
    num_predict: int = 400,
    temperature: float = 0.2,
    timeout: float = 180.0,
) -> str | None:
    base, use_key = resolve_ollama_base(force_check=True, timeout=min(timeout, 10.0))
    if not base:
        return None
    use_model = model or OLLAMA_VISION_MODEL
    try:
        import httpx

        r = httpx.post(
            f"{base}/api/chat",
            headers=_headers(use_key),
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
        resolve_ollama_base(force_check=True)
    except Exception:
        resolve_ollama_base(force_check=True)
    return None
