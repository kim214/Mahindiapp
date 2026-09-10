"""
Enrich CNN scan results with cloud Ollama vision + text recommendations.
"""

from __future__ import annotations

import os
from typing import Any

from PIL import Image

from disease_db import get_disease
from ollama_client import (
    OLLAMA_SCAN_ADVICE_ENABLED,
    OLLAMA_VISION_ENABLED,
    ollama_available,
    ollama_generate,
)
from vision_llm import analyze_maize_image

VISION_OVERRIDE_THRESHOLD = float(os.environ.get("OLLAMA_VISION_CNN_THRESHOLD", "0.58"))
# Skip slow vision LLM when CNN is already confident (big scan speed win).
VISION_SKIP_ABOVE = float(os.environ.get("OLLAMA_VISION_SKIP_ABOVE", "0.70"))
OLLAMA_SCAN_FAST = os.environ.get("OLLAMA_SCAN_FAST", "1").strip().lower() in (
    "1",
    "true",
    "yes",
)
SCAN_ADVICE_NUM_PREDICT = int(os.environ.get("OLLAMA_SCAN_NUM_PREDICT", "180"))


def _blend_probs(
    cnn_probs: dict[str, float],
    vision_label: str,
    vision_conf: float,
    weight: float,
) -> dict[str, float]:
    labels = set(cnn_probs) | {vision_label}
    blended = {label: cnn_probs.get(label, 0.0) * (1.0 - weight) for label in labels}
    blended[vision_label] = blended.get(vision_label, 0.0) + vision_conf * weight
    total = sum(blended.values()) or 1.0
    return {k: v / total for k, v in blended.items()}


def _merge_cnn_and_vision(
    cnn_label: str,
    cnn_conf: float,
    cnn_probs: dict[str, float],
    vision: dict[str, Any],
) -> tuple[str, float, dict[str, float], str]:
    v_label = vision["disease_name"]
    v_conf = float(vision["confidence"])

    if v_label == cnn_label:
        boosted = min(0.99, (cnn_conf + v_conf) / 2.0 + 0.06)
        return cnn_label, boosted, cnn_probs, "cnn+vision"

    if cnn_conf < VISION_OVERRIDE_THRESHOLD and v_conf >= 0.45:
        probs = _blend_probs(cnn_probs, v_label, v_conf, weight=0.62)
        return v_label, max(v_conf, probs.get(v_label, 0.0)), probs, "vision"

    if v_conf >= cnn_conf + 0.12 and v_conf >= 0.55:
        probs = _blend_probs(cnn_probs, v_label, v_conf, weight=0.55)
        return v_label, max(v_conf, probs.get(v_label, 0.0)), probs, "vision"

    return cnn_label, cnn_conf, cnn_probs, "cnn"


def _fallback_advice(info, confidence: float) -> str:
    pct = int(confidence * 100)
    if info.name == "Healthy":
        return (
            f"Analysis indicates healthy maize ({pct}% confidence). "
            "Continue weekly scouting and maintain balanced fertilization."
        )
    if info.type.value == "pest":
        return (
            f"Detected {info.name} with {pct}% confidence. "
            f"Urgency: {info.urgency.value}. First step: {info.treatment[0]}"
        )
    if info.type.value == "nutrient":
        return f"Detected {info.name} with {pct}% confidence. Recommended: {info.treatment[0]}"
    return (
        f"Detected {info.name} with {pct}% confidence. "
        f"Severity: {info.severity.value}. Recommended: {info.treatment[0]}"
    )


def generate_scan_advice(result: dict[str, Any], lang: str = "en") -> str:
    info = get_disease(result["disease_name"]) or get_disease("Healthy")
    if OLLAMA_SCAN_FAST or not OLLAMA_SCAN_ADVICE_ENABLED or not ollama_available():
        return _fallback_advice(info, float(result["confidence"]))

    lang_name = "Kiswahili" if lang == "sw" else "English"
    symptoms = ", ".join(result.get("symptoms", [])[:5])
    treatment = "; ".join(result.get("treatment", [])[:5])
    prevention = "; ".join(result.get("prevention", [])[:4])
    top_probs = sorted(
        result.get("probabilities", {}).items(),
        key=lambda x: x[1],
        reverse=True,
    )[:3]
    alt = ", ".join(f"{name} ({int(p * 100)}%)" for name, p in top_probs)
    vision_note = result.get("vision_symptoms", "")

    prompt = (
        f"You are Mahindai, a maize farming assistant for East African farmers.\n"
        f"A leaf photo was analyzed. Write practical advice in {lang_name}.\n\n"
        f"Detected: {result['disease_name']} ({int(float(result['confidence']) * 100)}% confidence)\n"
        f"Analysis: {result.get('analysis_source', 'cnn')}\n"
        f"Top predictions: {alt}\n"
        f"Overview: {result.get('overview', '')}\n"
        f"Symptoms: {symptoms}\n"
        f"Treatment: {treatment}\n"
        f"Prevention: {prevention}\n"
    )
    if vision_note:
        prompt += f"Visible in photo: {vision_note}\n"
    prompt += (
        "\nWrite 4 short bullet points: detection, action this week, treatment, prevention. "
        "Be farmer-friendly and concise."
    )

    advice = ollama_generate(
        prompt,
        lang=lang,
        num_predict=SCAN_ADVICE_NUM_PREDICT,
        temperature=0.3,
        timeout=90.0,
    )
    if advice:
        return advice

    return _fallback_advice(info, float(result["confidence"]))


def enrich_scan_prediction(
    image: Image.Image,
    result: dict[str, Any],
    class_names: list[str],
    lang: str = "en",
) -> dict[str, Any]:
    """Apply optional Ollama vision merge + cloud text recommendations."""
    result = dict(result)
    result["analysis_source"] = result.get("model_type", "cnn")
    result["vision_used"] = False
    result["ollama_advice"] = False

    cnn_conf = float(result["confidence"])
    vision = None
    if OLLAMA_VISION_ENABLED and cnn_conf < VISION_SKIP_ABOVE:
        vision = analyze_maize_image(
            image,
            class_names,
            result["disease_name"],
            cnn_conf,
        )

    if vision and vision.get("rejected"):
        result["vision_symptoms"] = vision.get("visible_symptoms", "")

    if vision and vision.get("disease_name"):
        label, conf, probs, source = _merge_cnn_and_vision(
            result["disease_name"],
            float(result["confidence"]),
            dict(result.get("probabilities", {})),
            vision,
        )
        result["vision_used"] = True
        result["vision_symptoms"] = vision.get("visible_symptoms", "")
        result["disease_name"] = label
        result["confidence"] = round(conf, 4)
        result["probabilities"] = probs
        result["analysis_source"] = source

        info = get_disease(label) or get_disease("Healthy")
        from disease_db import severity_to_api, urgency_to_risk

        result["severity"] = severity_to_api(info.severity)
        result["risk_level"] = urgency_to_risk(info.urgency)
        result["scan_status"] = info.scan_status
        result["overview"] = info.overview
        result["symptoms"] = info.symptoms
        result["causes"] = info.causes
        result["treatment"] = info.treatment
        result["prevention"] = info.prevention
        result["affected_area"] = info.affected_area_hint
        result["pathogen"] = info.pathogen
        result["disease_type"] = info.type.value
        result["urgency"] = info.urgency.value

    advice = generate_scan_advice(result, lang=lang)
    result["ai_advice"] = advice
    result["ollama_advice"] = OLLAMA_SCAN_ADVICE_ENABLED and ollama_available()
    return result
