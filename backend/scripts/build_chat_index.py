"""
Build and cache the chatbot TF-IDF index from dataset/Swahili (maize-only, Phase 1).

Usage:
    python scripts/build_chat_index.py
"""

from __future__ import annotations

import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
SRC = BACKEND_ROOT / "src"
sys.path.insert(0, str(SRC))

from swahili_chatbot import INDEX_FILE, INDEX_VERSION, get_chatbot  # noqa: E402


def main() -> None:
    if INDEX_FILE.exists():
        INDEX_FILE.unlink()
    bot = get_chatbot()
    print(f"Index version: {INDEX_VERSION}")
    print(f"Maize Q&A pairs indexed: {len(bot.entries)}")
    print(f"Curated knowledge entries: {len(bot._curated)}")
    print(f"Saved to {INDEX_FILE}")


if __name__ == "__main__":
    main()
