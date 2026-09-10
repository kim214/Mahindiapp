"""
Build semantic RAG embedding index (Phase 2).

Usage:
    python scripts/build_rag_index.py
"""

from __future__ import annotations

import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
SRC = BACKEND_ROOT / "src"
sys.path.insert(0, str(SRC))

from rag_engine import RAG_INDEX_FILE, RAG_VERSION, EMBED_MODEL  # noqa: E402
from swahili_chatbot import get_chatbot  # noqa: E402


def main() -> None:
    if RAG_INDEX_FILE.exists():
        RAG_INDEX_FILE.unlink()

    import swahili_chatbot as sc
    import rag_engine as re_mod

    sc._bot = None
    re_mod._rag = None

    bot = get_chatbot()
    if bot._rag is None:
        print("ERROR: RAG engine failed to initialize")
        sys.exit(1)

    print(f"RAG version: {RAG_VERSION}")
    print(f"Embedding model: {EMBED_MODEL}")
    print(f"Knowledge chunks: {len(bot._rag.chunks)}")
    print(f"Saved to {RAG_INDEX_FILE}")


if __name__ == "__main__":
    main()
