"""
Color and texture heuristics for maize disease detection in demo mode.
Supplements feature matching when no fine-tuned model is available.
"""

from __future__ import annotations

from typing import Dict, Tuple

import numpy as np
from PIL import Image


def analyze_image(image: Image.Image) -> Dict[str, float]:
    """Return per-class heuristic scores in [0, 1] based on visual cues."""
    img = image.convert("RGB").resize((256, 256))
    arr = np.array(img, dtype=np.float32) / 255.0
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    scores: Dict[str, float] = {k: 0.05 for k in [
        "Healthy", "Northern Corn Leaf Blight", "Gray Leaf Spot", "Common Rust",
        "Maize Streak Virus", "Fall Armyworm", "Corn Earworm", "Southern Corn Leaf Blight",
    ]}

    green_mask = (g > 0.35) & (g > r * 1.05) & (g > b * 1.05)
    yellow_mask = (r > 0.45) & (g > 0.45) & (b < 0.35)
    brown_mask = (r > 0.35) & (g > 0.25) & (g < r * 0.95) & (b < 0.25)
    tan_mask = (r > 0.45) & (g > 0.38) & (g < r) & (b < 0.3)
    orange_mask = (r > 0.55) & (g > 0.25) & (g < 0.55) & (b < 0.2)
    dark_mask = (r < 0.15) & (g < 0.15) & (b < 0.15)

    green_ratio = float(green_mask.mean())
    yellow_ratio = float(yellow_mask.mean())
    brown_ratio = float(brown_mask.mean())
    tan_ratio = float(tan_mask.mean())
    orange_ratio = float(orange_mask.mean())
    dark_ratio = float(dark_mask.mean())

    # Healthy: dominant green, low damage colors
    scores["Healthy"] = max(0.05, green_ratio * 1.4 - tan_ratio * 0.8 - brown_ratio * 0.5)

    # NCLB: elongated tan/brown lesions on green
    scores["Northern Corn Leaf Blight"] = max(0.05, tan_ratio * 1.2 + brown_ratio * 0.6 + green_ratio * 0.3)

    # Gray Leaf Spot: rectangular gray-tan patches
    gray_mask = (np.abs(r - g) < 0.08) & (g > 0.3) & (g < 0.65) & (b < 0.35)
    gray_ratio = float(gray_mask.mean())
    scores["Gray Leaf Spot"] = max(0.05, gray_ratio * 1.3 + tan_ratio * 0.5)

    # Common Rust: orange/rust pustules
    scores["Common Rust"] = max(0.05, orange_ratio * 1.5 + brown_ratio * 0.3)

    # MSV: fine yellow streaks — high yellow with green background
    scores["Maize Streak Virus"] = max(0.05, yellow_ratio * 1.4 + green_ratio * 0.4 - tan_ratio * 0.3)

    # Fall Armyworm: holes and ragged edges — dark spots + reduced uniform green
    edge_variance = float(np.std(g))
    scores["Fall Armyworm"] = max(0.05, dark_ratio * 1.2 + edge_variance * 1.5 - green_ratio * 0.2)

    # Corn Earworm: brown damage patches
    scores["Corn Earworm"] = max(0.05, brown_ratio * 1.0 + dark_ratio * 0.5)

    # Southern Corn Leaf Blight: tan lesions with yellow halos
    scores["Southern Corn Leaf Blight"] = max(0.05, tan_ratio * 0.9 + yellow_ratio * 0.6 + brown_ratio * 0.4)

    # Normalize
    total = sum(scores.values())
    if total > 0:
        scores = {k: v / total for k, v in scores.items()}

    return scores


def blend_scores(
    feature_scores: Dict[str, float],
    heuristic_scores: Dict[str, float],
    feature_weight: float = 0.75,
) -> Tuple[str, float, Dict[str, float]]:
    """Blend feature-matching and heuristic scores."""
    all_classes = set(feature_scores) | set(heuristic_scores)
    blended: Dict[str, float] = {}
    for cls in all_classes:
        fs = feature_scores.get(cls, 0.0)
        hs = heuristic_scores.get(cls, 0.0)
        blended[cls] = feature_weight * fs + (1 - feature_weight) * hs

    total = sum(blended.values())
    if total > 0:
        blended = {k: round(v / total, 4) for k, v in blended.items()}

    predicted = max(blended, key=blended.get)
    confidence = blended[predicted]
    # Boost confidence when top class clearly leads
    sorted_probs = sorted(blended.values(), reverse=True)
    if len(sorted_probs) > 1 and sorted_probs[0] > sorted_probs[1] * 1.5:
        confidence = min(0.97, confidence * 1.15)

    return predicted, round(confidence, 4), blended
