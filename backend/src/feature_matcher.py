"""
Reference-image matching using pretrained EfficientNet-B0 features.
Provides much better demo-mode accuracy than random predictions.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import torch
import torch.nn as nn
from PIL import Image
from torchvision import models, transforms

BACKEND_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = BACKEND_ROOT / "assets" / "reference"
CACHE_FILE = BACKEND_ROOT / "results" / "reference_features.json"

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]


def _build_feature_extractor() -> nn.Module:
    weights = models.EfficientNet_B0_Weights.IMAGENET1K_V1
    model = models.efficientnet_b0(weights=weights)
    model.classifier = nn.Identity()
    model.eval()
    return model


def _transform():
    return transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
    ])


class FeatureMatcher:
    """Match uploaded images to reference samples via cosine similarity."""

    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = _build_feature_extractor().to(self.device)
        self.transform = _transform()
        self.reference_features: Dict[str, List[List[float]]] = {}
        self._load_references()

    def _load_references(self) -> None:
        if CACHE_FILE.exists() and ASSETS_DIR.exists():
            with open(CACHE_FILE, encoding="utf-8") as f:
                self.reference_features = json.load(f)
            if self.reference_features:
                return

        if not ASSETS_DIR.exists():
            return

        features: Dict[str, List[List[float]]] = {}
        for class_dir in sorted(ASSETS_DIR.iterdir()):
            if not class_dir.is_dir():
                continue
            class_name = class_dir.name
            vectors = []
            for img_path in class_dir.glob("*"):
                if img_path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
                    continue
                try:
                    vec = self._extract(Image.open(img_path).convert("RGB"))
                    vectors.append(vec.tolist())
                except Exception:
                    continue
            if vectors:
                features[class_name] = vectors

        self.reference_features = features
        if features:
            CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump(features, f)

    @torch.no_grad()
    def _extract(self, image: Image.Image) -> np.ndarray:
        tensor = self.transform(image).unsqueeze(0).to(self.device)
        feat = self.model(tensor).cpu().numpy().flatten()
        norm = np.linalg.norm(feat)
        if norm > 0:
            feat = feat / norm
        return feat

    def predict(self, image: Image.Image, class_names: List[str]) -> Tuple[str, float, Dict[str, float]]:
        if not self.reference_features:
            return class_names[0], 0.5, {c: 1.0 / len(class_names) for c in class_names}

        query = self._extract(image)
        scores: Dict[str, float] = {}

        for cls in class_names:
            refs = self.reference_features.get(cls, [])
            if not refs:
                scores[cls] = 0.01
                continue
            similarities = [float(np.dot(query, np.array(r))) for r in refs]
            # Use max similarity (best matching reference image)
            scores[cls] = max(similarities)

        # Softmax with temperature for calibrated probabilities
        temp = 0.15
        exp_scores = {k: np.exp(v / temp) for k, v in scores.items()}
        total = sum(exp_scores.values())
        probs = {k: round(float(v / total), 4) for k, v in exp_scores.items()}

        predicted = max(probs, key=probs.get)
        confidence = probs[predicted]
        return predicted, confidence, probs

    def max_similarity(self, image: Image.Image) -> float:
        """Best cosine similarity to any stored reference image (1.0 if no references)."""
        if not self.reference_features:
            return 1.0
        query = self._extract(image)
        best = 0.0
        for refs in self.reference_features.values():
            for ref in refs:
                best = max(best, float(np.dot(query, np.array(ref))))
        return best

    @property
    def has_references(self) -> bool:
        return bool(self.reference_features)


_matcher: Optional[FeatureMatcher] = None


def get_feature_matcher() -> FeatureMatcher:
    global _matcher
    if _matcher is None:
        _matcher = FeatureMatcher()
    return _matcher
