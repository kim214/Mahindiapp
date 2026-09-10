"""
Ollama vision analysis for maize leaf scans (cloud VM only).
Requires a vision-capable model such as qwen2.5vl:7b on the GCP Ollama server.
"""

from __future__ import annotations

import base64
import io
import json
import re
from typing import Any

from PIL import Image

from ollama_client import OLLAMA_VISION_MODEL, ollama_chat, ollama_vision_available


def _image_to_base64(image: Image.Image) -> str:
    buf = io.BytesIO()
    rgb = image.convert("RGB")
    rgb.thumbnail((512, 512))
    rgb.save(buf, format="JPEG", quality=82)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _extract_json(text: str) -> dict[str, Any] | None:
    if not text:
        return None
    text = text.strip()
    try:
        data = json.loads(text)
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{[^{}]*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        return None


def normalize_disease_label(raw: str, class_names: list[str]) -> str | None:
    if not raw:
        return None
    cleaned = re.sub(r"\s+", " ", raw.strip())
    lookup = {name.lower(): name for name in class_names}
    low = cleaned.lower()
    if low in lookup:
        return lookup[low]

    from swahili_chatbot import DISEASE_ALIASES

    alias_key = low.replace("_", " ")
    if alias_key in DISEASE_ALIASES:
        mapped = DISEASE_ALIASES[alias_key]
        if mapped in class_names:
            return mapped

    for alias, disease in DISEASE_ALIASES.items():
        if alias in low and disease in class_names:
            return disease

    for name in class_names:
        if name.lower() in low or low in name.lower():
            return name
    return None


def analyze_maize_image(
    image: Image.Image,
    class_names: list[str],
    cnn_label: str,
    cnn_confidence: float,
) -> dict[str, Any] | None:
    """Return vision model diagnosis or None if unavailable / parse failed."""
    if not ollama_vision_available():
        return None

    classes = "\n".join(f"- {name}" for name in class_names)
    prompt = (
        "You are a maize agronomist analyzing a farmer's leaf photo.\n"
        f"Choose EXACTLY ONE label from this list:\n{classes}\n\n"
        f"CNN hint (may be wrong): {cnn_label} ({int(cnn_confidence * 100)}%).\n"
        "Reply with ONLY valid JSON, no markdown:\n"
        '{"disease_name":"<exact label from list>","confidence":0.85,'
        '"is_maize_leaf":true,"visible_symptoms":"brief note"}'
    )

    content = ollama_chat(
        [
            {
                "role": "user",
                "content": prompt,
                "images": [_image_to_base64(image)],
            }
        ],
        model=OLLAMA_VISION_MODEL,
        num_predict=200,
        temperature=0.15,
        timeout=120.0,
    )
    data = _extract_json(content or "")
    if not data:
        return None

    if data.get("is_maize_leaf") is False:
        return {
            "rejected": True,
            "disease_name": None,
            "confidence": 0.0,
            "visible_symptoms": data.get("visible_symptoms", ""),
            "raw": data,
        }

    label = normalize_disease_label(str(data.get("disease_name", "")), class_names)
    if not label:
        return None

    try:
        confidence = float(data.get("confidence", 0.5))
    except (TypeError, ValueError):
        confidence = 0.5
    confidence = max(0.0, min(0.99, confidence))

    return {
        "rejected": False,
        "disease_name": label,
        "confidence": confidence,
        "visible_symptoms": str(data.get("visible_symptoms", "")).strip(),
        "raw": data,
    }
