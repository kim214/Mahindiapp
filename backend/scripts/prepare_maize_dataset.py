"""
Prepare maize-only subset from PlantVillage dataset structure.
Filters the 4 Corn_(maize) classes from the full 38-class dataset.

Usage:
    python scripts/prepare_maize_dataset.py
    python scripts/prepare_maize_dataset.py --source "path/to/train" --valid "path/to/valid"
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = BACKEND_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from class_mapping import (  # noqa: E402
    DATASET_SEARCH_PATHS,
    MAIZE_PLANTVILLAGE_CLASSES,
    PLANTVILLAGE_TO_MAIZE,
    VALID_SEARCH_PATHS,
)

OUTPUT_TRAIN = BACKEND_ROOT / "data" / "maize" / "train"
OUTPUT_VAL = BACKEND_ROOT / "data" / "maize" / "val"


def find_dataset_root() -> tuple[Path | None, Path | None]:
    for train_rel in DATASET_SEARCH_PATHS:
        train_path = BACKEND_ROOT / train_rel if not Path(train_rel).is_absolute() else Path(train_rel)
        if train_path.exists() and any(train_path.iterdir()):
            # Find matching valid path
            for valid_rel in VALID_SEARCH_PATHS:
                valid_path = BACKEND_ROOT / valid_rel if not Path(valid_rel).is_absolute() else Path(valid_rel)
                if valid_path.exists():
                    return train_path, valid_path
            return train_path, None
    return None, None


def copy_maize_classes(source: Path, dest: Path, max_per_class: int | None = None) -> int:
    dest.mkdir(parents=True, exist_ok=True)
    count = 0
    for pv_class, maize_name in PLANTVILLAGE_TO_MAIZE.items():
        src_dir = source / pv_class
        if not src_dir.exists():
            print(f"  Warning: missing class folder: {pv_class}")
            continue
        dst_dir = dest / maize_name
        if dst_dir.exists():
            shutil.rmtree(dst_dir)
        dst_dir.mkdir(parents=True)
        images = [
            f for f in src_dir.iterdir()
            if f.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".JPG"}
        ]
        if max_per_class:
            images = images[:max_per_class]
        for img in images:
            shutil.copy2(img, dst_dir / img.name)
            count += 1
        print(f"  {maize_name}: {len(images)} images")
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare maize subset from PlantVillage")
    parser.add_argument("--source", type=str, help="Path to PlantVillage train folder")
    parser.add_argument("--valid", type=str, help="Path to PlantVillage valid folder")
    parser.add_argument("--max-per-class", type=int, default=None, help="Limit images per class")
    args = parser.parse_args()

    if args.source:
        train_src = Path(args.source)
        valid_src = Path(args.valid) if args.valid else None
    else:
        train_src, valid_src = find_dataset_root()

    if not train_src or not train_src.exists():
        print("PlantVillage dataset not found!")
        print("\nExpected structure:")
        print("  data/plantvillage/.../train/Corn_(maize)___healthy/")
        print("  data/plantvillage/.../train/Corn_(maize)___Northern_Leaf_Blight/")
        print("  etc.")
        print("\nDownload from Kaggle: new-plant-diseases-dataset")
        print("Then run: python scripts/prepare_maize_dataset.py --source <train_path> --valid <valid_path>")
        sys.exit(1)

    print(f"Train source: {train_src}")
    print(f"Valid source: {valid_src or '(split from train)'}")
    print("\nCopying maize classes...")

    total = copy_maize_classes(train_src, OUTPUT_TRAIN, args.max_per_class)
    if valid_src and valid_src.exists():
        copy_maize_classes(valid_src, OUTPUT_VAL, args.max_per_class)
    else:
        print("No valid folder — using 20% holdout from train for val")
        OUTPUT_VAL.mkdir(parents=True, exist_ok=True)
        import random
        random.seed(42)
        for maize_name in PLANTVILLAGE_TO_MAIZE.values():
            src_dir = OUTPUT_TRAIN / maize_name
            if not src_dir.exists():
                continue
            images = list(src_dir.glob("*"))
            random.shuffle(images)
            split = max(1, int(len(images) * 0.2))
            val_dir = OUTPUT_VAL / maize_name
            val_dir.mkdir(parents=True, exist_ok=True)
            for img in images[:split]:
                shutil.move(str(img), val_dir / img.name)

    print(f"\nDone — {total} training images in {OUTPUT_TRAIN}")
    print(f"Validation: {OUTPUT_VAL}")


if __name__ == "__main__":
    main()
