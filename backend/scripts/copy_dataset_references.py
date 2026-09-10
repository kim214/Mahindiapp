"""
Copy real sample images from the user's dataset into assets/reference/
for Gradio examples and demo-mode feature matching.

Usage:
    python scripts/copy_dataset_references.py
"""

from __future__ import annotations

import random
import shutil
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_ROOT.parent
SRC_DIR = BACKEND_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from class_mapping import USER_DATASET_PATHS, USER_DATASET_TO_MAIZE  # noqa: E402

ASSETS_DIR = BACKEND_ROOT / "assets" / "reference"
FEATURE_CACHE = BACKEND_ROOT / "results" / "reference_features.json"
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".JPG", ".JPEG", ".PNG"}
SAMPLES_PER_CLASS = 4


def find_source() -> Path | None:
    for rel in USER_DATASET_PATHS:
        p = PROJECT_ROOT / rel if not Path(rel).is_absolute() else Path(rel)
        if p.exists() and any(p.iterdir()):
            return p
    return None


def main() -> None:
    random.seed(42)
    source = find_source()
    if not source:
        print("Dataset not found at dataset/data/")
        sys.exit(1)

    if FEATURE_CACHE.exists():
        FEATURE_CACHE.unlink()

    total = 0
    for folder_name, display_name in USER_DATASET_TO_MAIZE.items():
        src = source / folder_name
        if not src.exists():
            continue

        dest = ASSETS_DIR / display_name
        if dest.exists():
            shutil.rmtree(dest)
        dest.mkdir(parents=True)

        images = [f for f in src.iterdir() if f.suffix in IMAGE_EXTS and f.is_file()]
        random.shuffle(images)
        for img in images[:SAMPLES_PER_CLASS]:
            out = dest / f"{img.stem}{img.suffix.lower()}"
            shutil.copy2(img, out)
            total += 1
        print(f"  {display_name}: {min(len(images), SAMPLES_PER_CLASS)} images")

    print(f"\nDone — {total} reference images from user dataset")
    print(f"Output: {ASSETS_DIR}")


if __name__ == "__main__":
    main()
