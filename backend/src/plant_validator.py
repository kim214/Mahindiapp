"""
Reject scans that are clearly not plant / maize leaf images (people, objects, sky, etc.).
Used before disease classification in API, Gradio, and Android flows.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional

import numpy as np
from PIL import Image


class PlantValidationError(Exception):
    """Raised when an uploaded image is not a suitable plant photo."""

    def __init__(
        self,
        code: str,
        message_en: str,
        message_sw: str,
        details: Optional[Dict[str, float]] = None,
    ):
        self.code = code
        self.message_en = message_en
        self.message_sw = message_sw
        self.details = details or {}
        super().__init__(message_en)


@dataclass
class PlantValidation:
    is_valid: bool
    code: str = "OK"
    message_en: str = ""
    message_sw: str = ""
    details: Dict[str, float] = field(default_factory=dict)


def _color_stats(image: Image.Image) -> Dict[str, float]:
    img = image.convert("RGB").resize((256, 256))
    arr = np.array(img, dtype=np.float32) / 255.0
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    green_mask = (g > 0.32) & (g > r * 1.04) & (g > b * 1.04)
    yellow_mask = (r > 0.42) & (g > 0.42) & (b < 0.38)
    brown_mask = (r > 0.30) & (g > 0.18) & (g < r * 0.98) & (b < 0.28)
    tan_mask = (r > 0.40) & (g > 0.32) & (g < r) & (b < 0.32)
    blue_mask = (b > 0.45) & (b > r * 1.08) & (b > g * 1.02)
    skin_mask = (r > 0.45) & (g > 0.28) & (g < r * 0.95) & (b > 0.15) & (b < 0.45) & (r - b < 0.35)
    gray_mask = (np.abs(r - g) < 0.07) & (np.abs(g - b) < 0.07) & (r > 0.25) & (r < 0.75)
    dark_mask = (r < 0.12) & (g < 0.12) & (b < 0.12)

    # Plant-like: green vegetation plus typical leaf damage colours on foliage
    plant_like = green_mask | (yellow_mask & green_mask) | (tan_mask & (green_mask | yellow_mask))

    return {
        "green_ratio": float(green_mask.mean()),
        "yellow_ratio": float(yellow_mask.mean()),
        "brown_ratio": float(brown_mask.mean()),
        "tan_ratio": float(tan_mask.mean()),
        "blue_ratio": float(blue_mask.mean()),
        "skin_ratio": float(skin_mask.mean()),
        "gray_ratio": float(gray_mask.mean()),
        "dark_ratio": float(dark_mask.mean()),
        "plant_like_ratio": float(plant_like.mean()),
        "color_std": float(arr.std()),
        "channel_std": float(np.mean([r.std(), g.std(), b.std()])),
    }


def validate_plant_image(
    image: Image.Image,
    *,
    demo_mode: bool = True,
    reference_similarity: Optional[float] = None,
    model_confidence: Optional[float] = None,
) -> PlantValidation:
    """
    Return validation result. Raises PlantValidationError when invalid (convenience wrapper below).
    """
    if image.width < 48 or image.height < 48:
        return PlantValidation(
            is_valid=False,
            code="INVALID_IMAGE",
            message_en="Image is too small. Use a clear photo of a maize leaf.",
            message_sw="Picha ni ndogo sana. Tumia picha wazi ya jani la mahindi.",
            details={"width": float(image.width), "height": float(image.height)},
        )

    stats = _color_stats(image)
    green = stats["green_ratio"]
    plant_like = stats["plant_like_ratio"]
    blue = stats["blue_ratio"]
    skin = stats["skin_ratio"]
    gray = stats["gray_ratio"]
    channel_std = stats["channel_std"]
    foliage = green + stats["yellow_ratio"] + stats["tan_ratio"] + stats["brown_ratio"] * 0.6

    plant_score = (
        plant_like * 2.2
        + green * 1.4
        + stats["yellow_ratio"] * 0.6
        + stats["tan_ratio"] * 0.5
        - blue * 2.8
        - skin * 3.5
        - max(0.0, gray - 0.35) * 1.2
    )

    stats["plant_score"] = round(plant_score, 4)

    # Obvious non-plant scenes
    if skin > 0.22 and green < 0.12:
        return _reject("NOT_PLANT", stats, face=True)

    if blue > 0.38 and green < 0.08:
        return _reject("NOT_PLANT", stats, sky=True)

    if gray > 0.55 and green < 0.06 and plant_like < 0.08:
        return _reject("NOT_PLANT", stats, urban=True)

    if channel_std < 0.035 and green < 0.05:
        return _reject("NOT_PLANT", stats, blank=True)

    if stats["dark_ratio"] > 0.92:
        return PlantValidation(
            is_valid=False,
            code="INVALID_IMAGE",
            message_en="Image is too dark. Retake the photo in better light.",
            message_sw="Picha ni giza sana. Piga picha tena kwenye mwanga bora.",
            details=stats,
        )

    # Core plant check — need visible foliage / leaf material
    if plant_score < 0.14 and foliage < 0.10:
        return _reject("NOT_PLANT", stats)

    if green < 0.05 and plant_like < 0.07 and foliage < 0.12:
        return _reject("NOT_PLANT", stats)

    # Demo mode: compare to maize reference embeddings when available
    if demo_mode and reference_similarity is not None:
        stats["reference_similarity"] = round(reference_similarity, 4)
        if reference_similarity < 0.42 and plant_score < 0.28:
            return _reject("NOT_MAIZE", stats, reference=True)

    # Trained model: low confidence on non-green images often means OOD
    if model_confidence is not None:
        stats["model_confidence"] = round(model_confidence, 4)
        if model_confidence < 0.22 and green < 0.08 and plant_score < 0.20:
            return _reject("NOT_PLANT", stats, model=True)

    return PlantValidation(is_valid=True, code="OK", details=stats)


def _reject(
    code: str,
    stats: Dict[str, float],
    *,
    face: bool = False,
    sky: bool = False,
    urban: bool = False,
    blank: bool = False,
    reference: bool = False,
    model: bool = False,
) -> PlantValidation:
    if face:
        en = "This looks like a person, not a plant. Please photograph a maize leaf."
        sw = "Hii inaonekana kama mtu, si mmea. Tafadhali piga picha ya jani la mahindi."
    elif sky:
        en = "This looks like sky or landscape, not a maize leaf. Center a leaf in the frame."
        sw = "Hii inaonekana kama anga au mandhari, si jani la mahindi. Weka jani katikati ya picha."
    elif urban:
        en = "This does not look like a plant. Upload or capture a clear maize leaf photo."
        sw = "Hii haionekani kama mmea. Pakia au piga picha wazi ya jani la mahindi."
    elif blank:
        en = "This image has almost no detail. Use a clear photo of a maize leaf."
        sw = "Picha hii haina maelezo ya kutosha. Tumia picha wazi ya jani la mahindi."
    elif reference:
        en = "This image does not match maize leaf patterns. Use a photo of a maize plant leaf."
        sw = "Picha hii hailingani na jani la mahindi. Tumia picha ya jani la mmea wa mahindi."
    elif model:
        en = "The image does not appear to be a maize leaf. Please try another photo."
        sw = "Picha haionekani kuwa jani la mahindi. Jaribu picha nyingine."
    else:
        en = (
            "No plant detected. Please upload or take a photo of a maize leaf "
            "(not people, animals, objects, or other scenes)."
        )
        sw = (
            "Hakuna mmea uliotambuliwa. Pakia au piga picha ya jani la mahindi "
            "(si watu, wanyama, vitu, au mandhari nyingine)."
        )

    return PlantValidation(
        is_valid=False,
        code=code,
        message_en=en,
        message_sw=sw,
        details=stats,
    )


def ensure_plant_image(
    image: Image.Image,
    *,
    demo_mode: bool = True,
    reference_similarity: Optional[float] = None,
    model_confidence: Optional[float] = None,
) -> PlantValidation:
    """Validate and raise PlantValidationError if the image is not acceptable."""
    result = validate_plant_image(
        image,
        demo_mode=demo_mode,
        reference_similarity=reference_similarity,
        model_confidence=model_confidence,
    )
    if not result.is_valid:
        raise PlantValidationError(
            result.code,
            result.message_en,
            result.message_sw,
            result.details,
        )
    return result
