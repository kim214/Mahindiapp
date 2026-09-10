"""
Prepare train/val split from the user's maize disease dataset.
Source: dataset/data/ (11 classes, real field images)

Usage:
    python scripts/prepare_user_dataset.py
"""

from __future__ import annotations

import argparse
import random
import shutil
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_ROOT.parent
SRC_DIR = BACKEND_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from class_mapping import USER_DATASET_PATHS, USER_DATASET_TO_MAIZE  # noqa: E402

OUTPUT_TRAIN = BACKEND_ROOT / "data" / "maize" / "train"
OUTPUT_VAL = BACKEND_ROOT / "data" / "maize" / "val"
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".JPG", ".JPEG", ".PNG"}


def find_source() -> Path | None:
    for rel in USER_DATASET_PATHS:
        p = PROJECT_ROOT / rel if not Path(rel).is_absolute() else Path(rel)
        if p.exists() and any(p.iterdir()):
            return p
    return None


def split_class(src_dir: Path, train_dir: Path, val_dir: Path, val_ratio: float = 0.2) -> tuple[int, int]:
    images = [f for f in src_dir.iterdir() if f.suffix in IMAGE_EXTS and f.is_file()]
    random.shuffle(images)
    n_val = max(1, int(len(images) * val_ratio)) if len(images) > 1 else 0
    val_imgs = images[:n_val]
    train_imgs = images[n_val:]

    train_dir.mkdir(parents=True, exist_ok=True)
    val_dir.mkdir(parents=True, exist_ok=True)

    for img in train_imgs:
        shutil.copy2(img, train_dir / img.name)
    for img in val_imgs:
        shutil.copy2(img, val_dir / img.name)

    return len(train_imgs), len(val_imgs)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=str, default=None)
    parser.add_argument("--val-ratio", type=float, default=0.2)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    random.seed(args.seed)
    source = Path(args.source) if args.source else find_source()

    if not source or not source.exists():
        print("Dataset not found! Expected: dataset/data/")
        sys.exit(1)

    print(f"Source: {source}")

    # Clean output
    for out in (OUTPUT_TRAIN, OUTPUT_VAL):
        if out.exists():
            shutil.rmtree(out)

    total_train = total_val = 0
    for folder_name, display_name in USER_DATASET_TO_MAIZE.items():
        src = source / folder_name
        if not src.exists():
            print(f"  Skip (missing): {folder_name}")
            continue
        tr, va = split_class(src, OUTPUT_TRAIN / display_name, OUTPUT_VAL / display_name, args.val_ratio)
        total_train += tr
        total_val += va
        print(f"  {display_name}: {tr} train, {va} val")

    print(f"\nDone — {total_train} train + {total_val} val images")
    print(f"Output: {OUTPUT_TRAIN.parent}")


if __name__ == "__main__":
    main()
