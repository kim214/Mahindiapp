"""
Map dataset folder names to Maize Health display names.
Supports:
  - User maize dataset (dataset/data/)
  - PlantVillage Corn_(maize) classes (notebook)
"""

from __future__ import annotations

# User dataset folder name (lowercase) -> Maize Health display name
USER_DATASET_TO_MAIZE: dict[str, str] = {
    "healthy": "Healthy",
    "fall army worm": "Fall Armyworm",
    "maize streak": "Maize Streak Virus",
    "stalk borer": "Stalk Borer",
    "herbicide burn": "Herbicide Burn",
    "magnesium deficiency": "Magnesium Deficiency",
    "nitrogen deficiency": "Nitrogen Deficiency",
    "potassium deficiency": "Potassium Deficiency",
    "sulphur deficiency": "Sulphur Deficiency",
    "zinc deficiency": "Zinc Deficiency",
    "multiple": "Multiple Conditions",
}

PLANTVILLAGE_TO_MAIZE: dict[str, str] = {
    "Corn_(maize)___healthy": "Healthy",
    "Corn_(maize)___Northern_Leaf_Blight": "Northern Corn Leaf Blight",
    "Corn_(maize)___Common_rust_": "Common Rust",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": "Gray Leaf Spot",
}

MAIZE_TO_USER_FOLDER: dict[str, str] = {v: k for k, v in USER_DATASET_TO_MAIZE.items()}

USER_DATASET_PATHS = [
    "dataset/data",
    "dataset/maizedisease/data",
    "../dataset/data",
]

DATASET_SEARCH_PATHS = [
    "data/plantvillage/New Plant Diseases Dataset(Augmented)/train",
    "data/plantvillage/train",
]

VALID_SEARCH_PATHS = [
    "data/plantvillage/New Plant Diseases Dataset(Augmented)/valid",
    "data/plantvillage/valid",
]
