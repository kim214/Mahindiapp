"""
Train MobileNet on maize disease images — port of crop-disease-prediction-end-to-end.ipynb

Notebook details:
  - Model: MobileNet (ImageNet weights, frozen base)
  - Input: 224x224 RGB
  - Augmentation: shear, zoom, width/height shift
  - Optimizer: Adam
  - Epochs: 25 (configurable)

Usage:
    python scripts/prepare_maize_dataset.py   # first
    python src/train_mobilenet.py --epochs 25
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = BACKEND_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

RESULTS_DIR = BACKEND_ROOT / "results"
MODEL_DIR = RESULTS_DIR / "plant_disease"
CLASS_INDICES_FILE = RESULTS_DIR / "class_indices.json"
KERAS_MODEL_FILE = RESULTS_DIR / "maize_mobilenet.keras"
DEFAULT_DATA = BACKEND_ROOT / "data" / "maize"


def train(
    data_dir: Path,
    epochs: int = 25,
    batch_size: int = 32,
    image_size: int = 224,
    steps_per_epoch: int = 150,
    validation_steps: int = 100,
    fine_tune: bool = False,
) -> None:
    import tensorflow as tf
    from tensorflow import keras

    train_dir = data_dir / "train"
    val_dir = data_dir / "val"
    if not train_dir.exists():
        raise FileNotFoundError(
            f"Training data not found at {train_dir}\n"
            "Run: python scripts/prepare_maize_dataset.py"
        )

    print(f"TensorFlow {tf.__version__}")
    print(f"Train: {train_dir}")
    print(f"Val:   {val_dir if val_dir.exists() else '(from train split)'}")

    # ── Augmentation (matches notebook) ──────────────────────────────────────
    train_datagen = keras.preprocessing.image.ImageDataGenerator(
        rescale=1 / 255.0,
        shear_range=0.2,
        zoom_range=0.2,
        width_shift_range=0.2,
        height_shift_range=0.2,
        fill_mode="nearest",
        validation_split=0.2 if not val_dir.exists() else 0.0,
    )
    test_datagen = keras.preprocessing.image.ImageDataGenerator(rescale=1 / 255.0)

    if val_dir.exists():
        train_data = train_datagen.flow_from_directory(
            str(train_dir),
            target_size=(image_size, image_size),
            batch_size=batch_size,
            class_mode="categorical",
        )
        val_data = test_datagen.flow_from_directory(
            str(val_dir),
            target_size=(image_size, image_size),
            batch_size=batch_size,
            class_mode="categorical",
        )
    else:
        train_data = train_datagen.flow_from_directory(
            str(train_dir),
            target_size=(image_size, image_size),
            batch_size=batch_size,
            class_mode="categorical",
            subset="training",
        )
        val_data = train_datagen.flow_from_directory(
            str(train_dir),
            target_size=(image_size, image_size),
            batch_size=batch_size,
            class_mode="categorical",
            subset="validation",
        )

    categories = list(train_data.class_indices.keys())
    print(f"Classes ({len(categories)}): {categories}")

    # Class weights for imbalanced dataset
    from collections import Counter
    counts = Counter(train_data.classes)
    total = len(train_data.classes)
    class_weight = {
        idx: total / (len(counts) * count)
        for idx, count in counts.items()
    }
    print(f"Class weights applied for {len(class_weight)} classes")

    # Save class indices (notebook format)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(CLASS_INDICES_FILE, "w", encoding="utf-8") as f:
        json.dump(train_data.class_indices, f, indent=2)
    with open(RESULTS_DIR / "class_names.json", "w", encoding="utf-8") as f:
        json.dump(categories, f, indent=2)

    # ── MobileNet model (matches notebook) ───────────────────────────────────
    input_shape = (image_size, image_size, 3)
    base_model = tf.keras.applications.MobileNet(
        weights="imagenet", include_top=False, input_shape=input_shape
    )
    base_model.trainable = fine_tune

    inputs = keras.Input(shape=input_shape)
    x = base_model(inputs, training=False)
    x = keras.layers.GlobalAveragePooling2D()(x)
    x = keras.layers.Dropout(0.2)(x)
    outputs = keras.layers.Dense(len(categories), activation="softmax")(x)
    model = keras.Model(inputs=inputs, outputs=outputs, name="MaizeHealth_MobileNet")

    model.compile(
        optimizer=keras.optimizers.Adam(),
        loss=keras.losses.CategoricalCrossentropy(),
        metrics=[keras.metrics.CategoricalAccuracy(), "accuracy"],
    )

    model.summary()

    # ── Train ────────────────────────────────────────────────────────────────
    callbacks = [
        keras.callbacks.EarlyStopping(
            monitor="val_loss", patience=5, restore_best_weights=True
        ),
        keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=3),
        keras.callbacks.ModelCheckpoint(
            str(KERAS_MODEL_FILE), save_best_only=True, monitor="val_accuracy"
        ),
    ]

    n_train = train_data.samples
    n_val = val_data.samples
    print(f"Training samples: {n_train}, validation samples: {n_val}")

    history = model.fit(
        train_data,
        validation_data=val_data,
        epochs=epochs,
        class_weight=class_weight,
        callbacks=callbacks,
    )

    # ── Save (notebook format + keras) ───────────────────────────────────────
    model.save(str(KERAS_MODEL_FILE))
    try:
        model.export(str(MODEL_DIR))
    except Exception as exc:
        print(f"SavedModel export skipped: {exc}")

    tflite_path = None
    try:
        converter = tf.lite.TFLiteConverter.from_keras_model(model)
        tflite_model = converter.convert()
        tflite_path = RESULTS_DIR / "maize_model.tflite"
        tflite_path.write_bytes(tflite_model)
    except Exception as exc:
        print(f"TFLite export skipped: {exc}")
        tflite_path = None

    final_acc = history.history.get("val_accuracy", history.history.get("accuracy", [0]))[-1]
    print(f"\nTraining complete!")
    print(f"  Validation accuracy: {final_acc:.2%}")
    print(f"  SavedModel: {MODEL_DIR}")
    print(f"  Keras:      {KERAS_MODEL_FILE}")
    print(f"  TFLite:     {tflite_path if tflite_path else '(skipped)'}")
    print(f"  Classes:    {CLASS_INDICES_FILE}")
    print("\nRestart Gradio/FastAPI to use the trained model.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Train MobileNet maize disease classifier")
    parser.add_argument("--data-dir", type=str, default=str(DEFAULT_DATA))
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--steps-per-epoch", type=int, default=150)
    parser.add_argument("--validation-steps", type=int, default=100)
    parser.add_argument("--fine-tune", action="store_true")
    args = parser.parse_args()

    train(
        data_dir=Path(args.data_dir),
        epochs=args.epochs,
        batch_size=args.batch_size,
        steps_per_epoch=args.steps_per_epoch,
        validation_steps=args.validation_steps,
        fine_tune=args.fine_tune,
    )


if __name__ == "__main__":
    main()
