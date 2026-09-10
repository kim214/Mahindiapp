"""
Phase 2+ — Semantic RAG engine for the maize chatbot.

Retrieval: disease_db + curated knowledge (no dataset Q&A in responses).
Generation: Ollama (primary) → Gemini → refuse (no extractive/dataset fallback when LLM is on).
"""

from __future__ import annotations

import os
import pickle
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

BACKEND_ROOT = Path(__file__).resolve().parent.parent
RAG_INDEX_FILE = BACKEND_ROOT / "results" / "rag_embeddings.pkl"
RAG_VERSION = 2
EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

RAG_MIN_SCORE = 0.25
TOP_K = 2
CONTEXT_MAX_CHARS = 500
TOTAL_CONTEXT_MAX = int(os.environ.get("RAG_CONTEXT_MAX", "2400"))

from ollama_client import (
    OLLAMA_KEEP_ALIVE,
    OLLAMA_MODEL_EN,
    OLLAMA_MODEL_SW,
    OLLAMA_NUM_CTX,
    OLLAMA_NUM_PREDICT,
    get_ollama_status,
    ollama_available,
    ollama_generate,
    ollama_generate_stream,
    ollama_headers,
    ollama_model_for_lang,
    resolve_ollama_base,
)

OLLAMA_FAST_MODE = os.environ.get("OLLAMA_FAST_MODE", "1").strip().lower() in ("1", "true", "yes")


def _gemini_key() -> str:
    return os.environ.get("GEMINI_API_KEY", "").strip()


def _gemini_model() -> str:
    return os.environ.get("GEMINI_MODEL", "gemini-3.6-flash").strip()


def _llm_provider() -> str:
    return os.environ.get("LLM_PROVIDER", "auto").strip().lower()


@dataclass
class KnowledgeChunk:
    chunk_id: str
    content_en: str
    content_sw: str
    source: str
    search_text: str


def _normalize_for_embed(text: str) -> str:
    text = re.sub(r"\s+", " ", text.strip())
    return text[:2000]


def build_knowledge_chunks(
    curated_entries: list[Any],
    dataset_entries: list[Any],
    format_en,
    format_sw,
    is_bad_answer,
    summarize,
    disease_sw: dict[str, str],
) -> list[KnowledgeChunk]:
    """Build searchable chunks from curated KB and disease_db only (no dataset Q&A)."""
    from disease_db import MAIZE_DISEASES

    chunks: list[KnowledgeChunk] = []
    seen: set[tuple[str, str]] = set()

    def add(cid: str, en: str, sw: str, source: str, extra_search: str = "") -> None:
        if not en and not sw:
            return
        key = (en[:100], sw[:100])
        if key in seen:
            return
        seen.add(key)
        search = _normalize_for_embed(f"{extra_search} {en} {sw}")
        chunks.append(KnowledgeChunk(cid, en.strip(), sw.strip(), source, search))

    for i, entry in enumerate(curated_entries):
        add(
            f"curated_{i}",
            entry.answer_en,
            entry.answer_sw,
            f"curated:{entry.intent}",
            " ".join(entry.questions_en + entry.questions_sw),
        )

    for name, info in MAIZE_DISEASES.items():
        sw_name = disease_sw.get(name, name)
        add(
            f"disease_{name}",
            format_en(info),
            format_sw(info),
            f"disease_db:{name}",
            f"{name} {sw_name} {info.type.value} {' '.join(info.symptoms[:3])}",
        )

    return chunks


class RAGEngine:
    """Semantic retrieval + optional LLM generation."""

    def __init__(self, chunk_builder: Any):
        self.chunks: list[KnowledgeChunk] = []
        self._embeddings: np.ndarray | None = None
        self._model = None
        self._llm_provider = "none"
        self._chunk_builder = chunk_builder
        self._load_or_build()

    def _get_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(EMBED_MODEL)
        return self._model

    def _load_or_build(self) -> None:
        if RAG_INDEX_FILE.exists():
            try:
                with open(RAG_INDEX_FILE, "rb") as f:
                    data = pickle.load(f)
                if data.get("version") == RAG_VERSION and data.get("model") == EMBED_MODEL:
                    self.chunks = data["chunks"]
                    self._embeddings = data["embeddings"]
                    return
            except Exception:
                pass
        self._build_index()

    def _build_index(self) -> None:
        curated, dataset, fmt_en, fmt_sw, bad, summ, dsw = self._chunk_builder()
        self.chunks = build_knowledge_chunks(curated, dataset, fmt_en, fmt_sw, bad, summ, dsw)
        if not self.chunks:
            return

        model = self._get_model()
        texts = [c.search_text for c in self.chunks]
        self._embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)

        RAG_INDEX_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(RAG_INDEX_FILE, "wb") as f:
            pickle.dump(
                {
                    "version": RAG_VERSION,
                    "model": EMBED_MODEL,
                    "chunks": self.chunks,
                    "embeddings": self._embeddings,
                },
                f,
            )

    def retrieve(self, query: str, top_k: int = TOP_K) -> list[tuple[KnowledgeChunk, float]]:
        if not self.chunks or self._embeddings is None:
            return []

        model = self._get_model()
        q_emb = model.encode([query], normalize_embeddings=True, show_progress_bar=False)[0]
        scores = np.dot(self._embeddings, q_emb)
        top_idx = np.argsort(scores)[::-1][: top_k * 2]
        hits = [
            (self.chunks[i], float(scores[i]))
            for i in top_idx
            if scores[i] > 0.05 and not self.chunks[i].source.startswith("dataset")
        ]
        return hits[:top_k]

    def _format_context(self, hits: list[tuple[KnowledgeChunk, float]], lang: str) -> str:
        parts = []
        total = 0
        for chunk, score in hits:
            text = chunk.content_sw if lang == "sw" else chunk.content_en
            if not text:
                text = chunk.content_en or chunk.content_sw
            text = text[:CONTEXT_MAX_CHARS]
            block = f"{text}"
            if total + len(block) > TOTAL_CONTEXT_MAX:
                break
            parts.append(block)
            total += len(block)
        return "\n".join(parts)

    def _compact_disease_context(self, disease_name: str | None, lang: str) -> str:
        if not disease_name:
            return ""
        from disease_db import get_disease

        info = get_disease(disease_name)
        if not info:
            return ""
        if lang == "sw":
            from swahili_chatbot import DISEASE_SW
            name = DISEASE_SW.get(info.name, info.name)
        else:
            name = info.name
        symptoms = "; ".join(info.symptoms[:3])
        treatment = "; ".join(info.treatment[:3])
        return f"{name}: {info.overview[:200]}. Symptoms: {symptoms}. Treatment: {treatment}."

    def _detect_llm_provider(self) -> str:
        provider = _llm_provider()
        if provider == "none":
            return "none"
        if provider == "gemini" and _gemini_key():
            return "gemini"
        if provider == "ollama":
            return "ollama" if ollama_available() else "none"

        if _gemini_key():
            return "gemini"
        if ollama_available():
            return "ollama"
        return "none"

    def _ollama_available(self) -> bool:
        return ollama_available()

    def _build_prompt(self, question: str, context: str, lang: str, scan_block: str = "") -> str:
        lang_name = "Kiswahili" if lang == "sw" else "English"
        notes = context.strip()[:TOTAL_CONTEXT_MAX] if context.strip() else ""
        scan_bit = scan_block.strip()[:800] if scan_block else ""
        extra = ""
        if notes:
            extra += f"\nNotes: {notes}"
        if scan_bit:
            extra += f"\nScan: {scan_bit}"
        return (
            f"You are Mahindai, a maize farming assistant in East Africa. "
            f"Reply in {lang_name}. Give clear, practical advice with steps farmers "
            f"can use this week. Use bullet points when helpful.{extra}\n\n"
            f"Question: {question}\n\nAnswer:"
        )

    def _generate_ollama(self, prompt: str, lang: str = "en") -> str | None:
        return ollama_generate(prompt, lang, temperature=0.4, timeout=300.0)

    def warmup(self) -> None:
        """Preload Ollama model so first chat is faster."""
        base, use_key = resolve_ollama_base(force_check=True)
        if not base:
            return
        try:
            import httpx

            headers = ollama_headers()
            for model in {OLLAMA_MODEL_EN, OLLAMA_MODEL_SW}:
                httpx.post(
                    f"{base}/api/generate",
                    headers=headers,
                    json={
                        "model": model,
                        "prompt": "OK",
                        "stream": False,
                        "keep_alive": OLLAMA_KEEP_ALIVE,
                        "options": {"num_predict": 8, "num_ctx": 512},
                    },
                    timeout=300.0,
                )
        except Exception:
            pass

    def _generate_gemini(self, prompt: str) -> str | None:
        api_key = _gemini_key()
        if not api_key:
            return None
        try:
            import httpx
            model = _gemini_model()
            url = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                f"{model}:generateContent?key={api_key}"
            )
            body = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.3, "maxOutputTokens": 600},
            }
            r = httpx.post(url, json=body, timeout=60.0)
            if r.status_code == 200:
                data = r.json()
                parts = data["candidates"][0]["content"]["parts"]
                return parts[0]["text"].strip()
            # Fallback models if primary unavailable
            if r.status_code == 404:
                for fallback in ("gemini-2.5-flash", "gemini-2.0-flash-lite"):
                    if fallback == model:
                        continue
                    url2 = (
                        "https://generativelanguage.googleapis.com/v1beta/models/"
                        f"{fallback}:generateContent?key={api_key}"
                    )
                    r2 = httpx.post(url2, json=body, timeout=60.0)
                    if r2.status_code == 200:
                        return r2.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception:
            pass
        return None

    def _compose_extractive(self, hits: list[tuple[KnowledgeChunk, float]], lang: str) -> str:
        """Fallback when no LLM — return best semantic match, lightly trimmed."""
        chunk, score = hits[0]
        text = chunk.content_sw if lang == "sw" else chunk.content_en
        if not text:
            text = chunk.content_en or chunk.content_sw
        if len(text) > 900:
            text = text[:900].rsplit(".", 1)[0] + "."
        return text.strip()

    def _generate(self, question: str, context: str, lang: str, scan_block: str = "") -> tuple[str, str]:
        prompt = self._build_prompt(question, context, lang, scan_block)
        provider = _llm_provider()

        # Ollama first when configured (cloud AI is primary)
        if provider in ("auto", "ollama") and self._ollama_available():
            out = self._generate_ollama(prompt, lang)
            if out:
                self._llm_provider = "ollama"
                return out, "ollama"

        if provider in ("auto", "gemini") and _gemini_key():
            out = self._generate_gemini(prompt)
            if out:
                self._llm_provider = "gemini"
                return out, "gemini"

        self._llm_provider = "none"
        return "", "none"

    def _disease_context(self, disease_name: str | None, lang: str) -> str:
        if not disease_name:
            return ""
        from disease_db import get_disease

        info = get_disease(disease_name)
        if not info:
            return ""
        if lang == "sw":
            from swahili_chatbot import _format_disease_answer_sw
            return _format_disease_answer_sw(info)
        from swahili_chatbot import _format_disease_answer_en
        return _format_disease_answer_en(info)

    def _llm_required(self) -> bool:
        provider = _llm_provider()
        if provider == "none":
            return False
        if provider == "ollama":
            return self._ollama_available()
        if provider == "gemini":
            return bool(_gemini_key())
        return self._ollama_available() or bool(_gemini_key())

    def _prepare_context(
        self,
        message: str,
        lang: str,
        scan_context: dict | None,
        disease_hint: str | None,
    ) -> tuple[str, str, float, list]:
        retrieval_score = 0.5
        hits: list = []

        if OLLAMA_FAST_MODE:
            if disease_hint:
                context = self._compact_disease_context(disease_hint, lang)
                retrieval_score = 0.75
            else:
                context = ""
        else:
            hits = self.retrieve(message, top_k=TOP_K)
            if hits and hits[0][1] >= RAG_MIN_SCORE:
                context = self._format_context(hits, lang)
                retrieval_score = hits[0][1]
            elif disease_hint:
                context = self._compact_disease_context(disease_hint, lang)
                retrieval_score = 0.75
            else:
                context = ""

        scan_block = ""
        if scan_context:
            from scan_context import ScanContext

            ctx = ScanContext.from_dict(scan_context)
            if ctx:
                scan_block = ctx.format_prompt_block(lang)[:800]

        return context, scan_block, retrieval_score, hits

    def answer(
        self,
        message: str,
        lang: str = "en",
        scan_context: dict | None = None,
        disease_hint: str | None = None,
    ) -> dict | None:
        """
        LLM-first answer. Fast mode skips slow embedding search.
        """
        if not self._llm_required():
            return None

        context, scan_block, retrieval_score, hits = self._prepare_context(
            message, lang, scan_context, disease_hint
        )
        generated, llm_used = self._generate(message, context, lang, scan_block)

        if generated:
            return {
                "response": generated,
                "confidence": round(retrieval_score, 3),
                "source": "ollama" if llm_used == "ollama" else f"rag+{llm_used}",
                "retrieval_score": retrieval_score,
                "chunks_used": [c.chunk_id for c, _ in hits[:2]],
                "llm_provider": llm_used,
            }

        return None

    def answer_stream(
        self,
        message: str,
        lang: str = "en",
        scan_context: dict | None = None,
        disease_hint: str | None = None,
    ):
        """Stream LLM tokens for live typing effect in the chat UI."""
        if not self._llm_required():
            return

        context, scan_block, _retrieval_score, _hits = self._prepare_context(
            message, lang, scan_context, disease_hint
        )
        prompt = self._build_prompt(message, context, lang, scan_block)
        provider = _llm_provider()

        if provider in ("auto", "ollama") and self._ollama_available():
            yielded = False
            for token in ollama_generate_stream(prompt, lang, temperature=0.35, timeout=120.0):
                yielded = True
                yield token
            if yielded:
                self._llm_provider = "ollama"
                return

        if provider in ("auto", "gemini") and _gemini_key():
            out = self._generate_gemini(prompt)
            if out:
                self._llm_provider = "gemini"
                yield out
                return

        self._llm_provider = "none"


def get_engine_status() -> dict:
    """Check which AI backend is active (no secrets returned)."""
    key = _gemini_key()
    provider = _llm_provider()
    status = {
        "provider_setting": provider,
        "gemini_key_set": bool(key),
        "gemini_key_format_ok": key.startswith("AIza") if key else False,
        "gemini_working": False,
        "gemini_message": "",
        "ollama_working": False,
        "active_mode": "semantic only",
    }

    if key and not key.startswith("AIza"):
        status["gemini_message"] = (
            "Key format looks wrong — use a Google AI Studio key starting with AIzaSy (not AQ.)"
        )
    elif key:
        try:
            import httpx
            model = _gemini_model()
            url = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                f"{model}:generateContent?key={key}"
            )
            r = httpx.post(
                url,
                json={"contents": [{"parts": [{"text": "OK"}]}]},
                timeout=12.0,
            )
            if r.status_code == 200:
                status["gemini_working"] = True
                status["gemini_message"] = f"Connected ({model})"
                status["active_mode"] = "Gemini AI + RAG"
            else:
                err = r.json().get("error", {}).get("message", r.text[:120])
                status["gemini_message"] = f"Failed HTTP {r.status_code}: {err}"
        except Exception as exc:
            status["gemini_message"] = f"Connection error: {exc}"

    ai = get_ollama_status()
    status["ollama_working"] = ai.get("reachable", False)
    if status["ollama_working"]:
        status["ollama_message"] = (
            f"Connected EN={OLLAMA_MODEL_EN}, SW={OLLAMA_MODEL_SW}"
        )
        status["ollama_models"] = {"en": OLLAMA_MODEL_EN, "sw": OLLAMA_MODEL_SW}
        status["ollama_active_base"] = ai.get("active_base", "")
        status["active_mode"] = "Ollama AI (primary)"

    if not status["gemini_working"] and not status["ollama_working"]:
        status["active_mode"] = "Ollama offline — chat unavailable"

    return status


_rag: RAGEngine | None = None


def get_rag_engine(chunk_builder: Any) -> RAGEngine:
    global _rag
    if _rag is None:
        _rag = RAGEngine(chunk_builder)
    return _rag
