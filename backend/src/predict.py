"""
Maize disease prediction — TFLite / Keras MobileNet / PyTorch EfficientNet / demo fallback.
Priority: TFLite (portable) > Keras MobileNet > PyTorch EfficientNet > Smart demo mode
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
from PIL import Image

from disease_db import (
    MAIZE_DISEASES,
    DiseaseInfo,
    get_disease,
    severity_to_api,
    urgency_to_risk,
)
from image_heuristics import analyze_image, blend_scores
from plant_validator import PlantValidationError, ensure_plant_image
from scan_advisor import enrich_scan_prediction

BACKEND_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = BACKEND_ROOT / "results"
CLASS_NAMES_FILE = RESULTS_DIR / "class_names.json"
CLASS_INDICES_FILE = RESULTS_DIR / "class_indices.json"
TFLITE_MODEL_FILE = RESULTS_DIR / "maize_model.tflite"
KERAS_MODEL_FILE = RESULTS_DIR / "maize_mobilenet.keras"
KERAS_SAVEDMODEL_DIR = RESULTS_DIR / "plant_disease"
PYTORCH_WEIGHTS = RESULTS_DIR / "maize_efficientnet_b0.pth"


def load_class_names() -> List[str]:
    if CLASS_NAMES_FILE.exists():
        with open(CLASS_NAMES_FILE, encoding="utf-8") as f:
            return json.load(f)
    return list(MAIZE_DISEASES.keys())


_matcher_failed = False


def _safe_feature_matcher():
    """Return the torch reference matcher, or None if torch / weights are unavailable."""
    global _matcher_failed
    if _matcher_failed:
        return None
    try:
        from feature_matcher import get_feature_matcher

        return get_feature_matcher()
    except Exception as exc:
        _matcher_failed = True
        print(f"Reference feature matcher unavailable, using heuristics only: {exc}")
        return None


class MaizePredictor:
    """Predict maize health class from leaf/plant images."""

    def __init__(self):
        self.class_names = load_class_names()
        self.keras_model = None
        self.savedmodel_fn = None
        self.torch_model = None
        self.tflite_interpreter = None
        self.tflite_input = None
        self.tflite_output = None
        self.demo_mode = True
        self.model_type = "demo"
        self._load_tflite()
        if self.demo_mode:
            self._load_keras()
        if self.demo_mode:
            self._load_pytorch()

    def _apply_class_indices(self) -> None:
        if CLASS_INDICES_FILE.exists():
            with open(CLASS_INDICES_FILE, encoding="utf-8") as f:
                indices = json.load(f)
            self.class_names = [k for k, _ in sorted(indices.items(), key=lambda x: x[1])]
        elif CLASS_NAMES_FILE.exists():
            self.class_names = load_class_names()

    def _load_tflite(self) -> None:
        if not TFLITE_MODEL_FILE.exists():
            return
        try:
            import tensorflow as tf

            interpreter = tf.lite.Interpreter(model_path=str(TFLITE_MODEL_FILE))
            interpreter.allocate_tensors()
            self.tflite_interpreter = interpreter
            self.tflite_input = interpreter.get_input_details()[0]
            self.tflite_output = interpreter.get_output_details()[0]
            self.demo_mode = False
            self.model_type = "mobilenet_tflite"
            self._apply_class_indices()
        except Exception as exc:
            print(f"TFLite model load failed: {exc}")
            self.tflite_interpreter = None

    def _load_keras(self) -> None:
        model_path = KERAS_MODEL_FILE if KERAS_MODEL_FILE.exists() else None
        if model_path is None and KERAS_SAVEDMODEL_DIR.exists():
            model_path = KERAS_SAVEDMODEL_DIR

        if model_path is None:
            return

        try:
            import tensorflow as tf
        except Exception as exc:
            print(f"TensorFlow unavailable: {exc}")
            return

        # Native .keras / .h5 files load with Keras 3 directly.
        if model_path.is_file():
            try:
                self.keras_model = tf.keras.models.load_model(str(model_path))
                self.demo_mode = False
                self.model_type = "mobilenet_keras"
                self._apply_class_indices()
                return
            except Exception as exc:
                print(f"Keras model load failed: {exc}")
                self.keras_model = None
            if not KERAS_SAVEDMODEL_DIR.exists():
                return
            model_path = KERAS_SAVEDMODEL_DIR

        # Legacy TF SavedModel directory (model.save('plant_disease') from the notebook).
        # Keras 3 (TF >= 2.16) can no longer load these with load_model(), so use the
        # raw serving signature instead.
        try:
            loaded = tf.saved_model.load(str(model_path))
            fn = loaded.signatures["serving_default"]
            self._savedmodel_ref = loaded  # keep variables alive
            self._savedmodel_input = next(iter(fn.structured_input_signature[1].keys()))
            self._savedmodel_output = next(iter(fn.structured_outputs.keys()))
            self.savedmodel_fn = fn
            self.demo_mode = False
            self.model_type = "mobilenet_keras"
            self._apply_class_indices()
        except Exception as exc:
            print(f"SavedModel load failed: {exc}")
            self.savedmodel_fn = None

    def _load_pytorch(self) -> None:
        if not PYTORCH_WEIGHTS.exists():
            return
        try:
            import torch
            import torch.nn as nn
            from torchvision import models, transforms

            self._torch_transform = transforms.Compose([
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
            ])
            weights = models.EfficientNet_B0_Weights.IMAGENET1K_V1
            model = models.efficientnet_b0(weights=weights)
            model.classifier[1] = nn.Linear(model.classifier[1].in_features, len(self.class_names))
            state = torch.load(PYTORCH_WEIGHTS, map_location="cpu")
            if isinstance(state, dict) and "model_state_dict" in state:
                model.load_state_dict(state["model_state_dict"])
                if "class_names" in state:
                    self.class_names = state["class_names"]
            else:
                model.load_state_dict(state)
            model.eval()
            self.torch_model = model
            self.demo_mode = False
            self.model_type = "efficientnet_pytorch"
        except Exception:
            self.torch_model = None

    @property
    def status_message(self) -> str:
        if self.model_type == "mobilenet_tflite":
            return f"Trained MobileNet TFLite loaded ({len(self.class_names)} classes) — from your dataset"
        if self.model_type == "mobilenet_keras":
            return f"Trained MobileNet loaded ({len(self.class_names)} classes) — from your dataset"
        if self.model_type == "efficientnet_pytorch":
            return f"Trained EfficientNet loaded ({len(self.class_names)} classes)"
        return "Smart analysis mode — reference matching + visual heuristics"

    def _tflite_predict(self, image: Image.Image) -> Tuple[str, float, Dict[str, float]]:
        img = image.resize((224, 224))
        arr = np.array(img, dtype=np.float32) / 255.0
        arr = np.expand_dims(arr, axis=0)
        self.tflite_interpreter.set_tensor(self.tflite_input["index"], arr)
        self.tflite_interpreter.invoke()
        preds = self.tflite_interpreter.get_tensor(self.tflite_output["index"])[0]
        probs = {self.class_names[i]: float(preds[i]) for i in range(len(self.class_names))}
        best_idx = int(np.argmax(preds))
        return self.class_names[best_idx], float(preds[best_idx]), probs

    def _keras_predict(self, image: Image.Image) -> Tuple[str, float, Dict[str, float]]:
        import numpy as np
        img = image.resize((224, 224))
        arr = np.array(img, dtype=np.float32) / 255.0
        arr = np.expand_dims(arr, axis=0)
        if self.savedmodel_fn is not None:
            import tensorflow as tf
            out = self.savedmodel_fn(**{self._savedmodel_input: tf.constant(arr)})
            preds = out[self._savedmodel_output].numpy()[0]
        else:
            preds = self.keras_model.predict(arr, verbose=0)[0]
        probs = {self.class_names[i]: float(preds[i]) for i in range(len(self.class_names))}
        best_idx = int(np.argmax(preds))
        return self.class_names[best_idx], float(preds[best_idx]), probs

    def _demo_predict(self, image: Image.Image) -> Tuple[str, float, Dict[str, float]]:
        matcher = _safe_feature_matcher()
        heur_scores = analyze_image(image)
        if matcher is not None and matcher.has_references:
            feat_label, feat_conf, feat_probs = matcher.predict(image, self.class_names)
            return blend_scores(feat_probs, heur_scores, feature_weight=0.78)
        return blend_scores(
            {c: 1.0 / len(self.class_names) for c in self.class_names},
            heur_scores,
            feature_weight=0.0,
        )

    def predict(self, image: Union[Image.Image, str, Path]) -> Dict:
        if isinstance(image, (str, Path)):
            image = Image.open(image).convert("RGB")
        else:
            image = image.convert("RGB")

        ref_sim = None
        if self.demo_mode:
            matcher = _safe_feature_matcher()
            if matcher is not None and matcher.has_references:
                ref_sim = matcher.max_similarity(image)

        ensure_plant_image(image, demo_mode=self.demo_mode, reference_similarity=ref_sim)

        if self.tflite_interpreter is not None:
            label, confidence, probs = self._tflite_predict(image)
        elif self.keras_model is not None or self.savedmodel_fn is not None:
            label, confidence, probs = self._keras_predict(image)
        elif self.torch_model is not None:
            label, confidence, probs = self._torch_predict(image)
        else:
            label, confidence, probs = self._demo_predict(image)

        # Secondary check when trained model is very uncertain on non-green images
        if not self.demo_mode and confidence < 0.22:
            from plant_validator import validate_plant_image
            stats = validate_plant_image(
                image,
                demo_mode=False,
                model_confidence=confidence,
            )
            if not stats.is_valid:
                raise PlantValidationError(
                    stats.code,
                    stats.message_en,
                    stats.message_sw,
                    stats.details,
                )

        info = get_disease(label) or get_disease("Healthy")
        result = self._build_result(label, confidence, probs, info)
        result["demo_mode"] = self.demo_mode
        result["model_type"] = self.model_type
        result = enrich_scan_prediction(image, result, self.class_names)
        return result

    def _torch_predict(self, image: Image.Image) -> Tuple[str, float, Dict[str, float]]:
        import torch
        tensor = self._torch_transform(image).unsqueeze(0)
        with torch.no_grad():
            logits = self.torch_model(tensor)
            probabilities = torch.softmax(logits, dim=1)[0].numpy()
        probs = {self.class_names[i]: float(probabilities[i]) for i in range(len(self.class_names))}
        best_idx = int(np.argmax(probabilities))
        return self.class_names[best_idx], float(probabilities[best_idx]), probs

    def _build_result(self, label, confidence, probs, info: DiseaseInfo) -> Dict:
        return {
            "disease_name": label,
            "confidence": round(confidence, 4),
            "probabilities": probs,
            "demo_mode": self.demo_mode,
            "severity": severity_to_api(info.severity),
            "risk_level": urgency_to_risk(info.urgency),
            "scan_status": info.scan_status,
            "overview": info.overview,
            "symptoms": info.symptoms,
            "causes": info.causes,
            "treatment": info.treatment,
            "prevention": info.prevention,
            "ai_advice": self._generate_advice(info, confidence),
            "affected_area": info.affected_area_hint,
            "pathogen": info.pathogen,
            "disease_type": info.type.value,
            "urgency": info.urgency.value,
        }

    @staticmethod
    def _generate_advice(info: DiseaseInfo, confidence: float) -> str:
        pct = int(confidence * 100)
        if info.name == "Healthy":
            return f"Analysis indicates healthy maize ({pct}% confidence). Continue weekly scouting and maintain balanced fertilization."
        if info.type.value == "pest":
            return f"Detected {info.name} with {pct}% confidence. Urgency: {info.urgency.value}. First step: {info.treatment[0]}"
        if info.type.value == "nutrient":
            return f"Detected {info.name} with {pct}% confidence. Recommended: {info.treatment[0]}"
        return f"Detected {info.name} with {pct}% confidence. Severity: {info.severity.value}. Recommended: {info.treatment[0]}"

    def compare_diseases(self, name_a: str, name_b: str) -> str:
        a, b = get_disease(name_a), get_disease(name_b)
        if not a or not b:
            return "One or both disease names were not found."
        return (
            f"## Comparison: {a.name} vs {b.name}\n\n"
            f"| Attribute | {a.name} | {b.name} |\n|---|---|---|\n"
            f"| Type | {a.type.value} | {b.type.value} |\n"
            f"| Severity | {a.severity.value} | {b.severity.value} |\n\n"
            f"**{a.name}:** {a.symptoms[0]}\n\n**{b.name}:** {b.symptoms[0]}"
        )


_predictor: Optional[MaizePredictor] = None


def get_predictor() -> MaizePredictor:
    global _predictor
    if _predictor is None:
        _predictor = MaizePredictor()
    return _predictor
