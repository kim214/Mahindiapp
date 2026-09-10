"""
Train EfficientNet-B0 on maize disease image dataset.

Expected dataset layout (ImageFolder format):
    data/maize/
        train/
            Healthy/
            Northern Corn Leaf Blight/
            ...
        val/
            Healthy/
            ...

Usage:
    cd backend
    python src/train.py --data-dir data/maize --epochs 15
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

from predict import BACKEND_ROOT, build_model, load_class_names

RESULTS_DIR = BACKEND_ROOT / "results"
DEFAULT_OUTPUT = RESULTS_DIR / "maize_efficientnet_b0.pth"


def get_dataloaders(data_dir: Path, batch_size: int, image_size: int = 224):
    train_tf = transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.RandomHorizontalFlip(),
            transforms.RandomRotation(15),
            transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]
    )
    val_tf = transforms.Compose(
        [
            transforms.Resize((image_size, image_size)),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]
    )

    train_dir = data_dir / "train"
    val_dir = data_dir / "val"
    if not train_dir.exists():
        raise FileNotFoundError(
            f"Training directory not found: {train_dir}\n"
            "Create folders per class under data/maize/train/ and data/maize/val/"
        )

    train_ds = datasets.ImageFolder(train_dir, transform=train_tf)
    val_ds = (
        datasets.ImageFolder(val_dir, transform=val_tf)
        if val_dir.exists()
        else None
    )

    train_loader = DataLoader(
        train_ds, batch_size=batch_size, shuffle=True, num_workers=2, pin_memory=True
    )
    val_loader = (
        DataLoader(val_ds, batch_size=batch_size, shuffle=False, num_workers=2)
        if val_ds
        else None
    )
    return train_loader, val_loader, train_ds.classes


def train_epoch(model, loader, criterion, optimizer, device):
    model.train()
    running_loss = 0.0
    correct = 0
    total = 0
    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()
        running_loss += loss.item() * images.size(0)
        _, predicted = outputs.max(1)
        total += labels.size(0)
        correct += predicted.eq(labels).sum().item()
    return running_loss / total, 100.0 * correct / total


@torch.no_grad()
def evaluate(model, loader, criterion, device):
    model.eval()
    running_loss = 0.0
    correct = 0
    total = 0
    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        outputs = model(images)
        loss = criterion(outputs, labels)
        running_loss += loss.item() * images.size(0)
        _, predicted = outputs.max(1)
        total += labels.size(0)
        correct += predicted.eq(labels).sum().item()
    return running_loss / total, 100.0 * correct / total


def main():
    parser = argparse.ArgumentParser(description="Train Maize Health AI classifier")
    parser.add_argument("--data-dir", type=str, default="data/maize", help="Dataset root")
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--output", type=str, default=str(DEFAULT_OUTPUT))
    parser.add_argument("--freeze-backbone", action="store_true", help="Train classifier head only")
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    if not data_dir.is_absolute():
        data_dir = BACKEND_ROOT / data_dir

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")

    train_loader, val_loader, class_names = get_dataloaders(data_dir, args.batch_size)
    print(f"Classes ({len(class_names)}): {class_names}")

    model = build_model(len(class_names)).to(device)
    if args.freeze_backbone:
        for param in model.features.parameters():
            param.requires_grad = False

    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(filter(lambda p: p.requires_grad, model.parameters()), lr=args.lr)
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=5, gamma=0.5)

    best_acc = 0.0
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    for epoch in range(1, args.epochs + 1):
        t0 = time.time()
        train_loss, train_acc = train_epoch(model, train_loader, criterion, optimizer, device)
        msg = f"Epoch {epoch}/{args.epochs} — loss: {train_loss:.4f}, acc: {train_acc:.1f}%"

        if val_loader:
            val_loss, val_acc = evaluate(model, val_loader, criterion, device)
            msg += f" | val loss: {val_loss:.4f}, val acc: {val_acc:.1f}%"
            if val_acc > best_acc:
                best_acc = val_acc
                torch.save(
                    {
                        "model_state_dict": model.state_dict(),
                        "class_names": class_names,
                        "val_accuracy": val_acc,
                        "epoch": epoch,
                    },
                    output_path,
                )
                print(f"  Saved best model ({val_acc:.1f}%) → {output_path}")
        else:
            torch.save(
                {"model_state_dict": model.state_dict(), "class_names": class_names, "epoch": epoch},
                output_path,
            )

        print(f"{msg} ({time.time() - t0:.1f}s)")
        scheduler.step()

    # Sync class names to results/class_names.json
    with open(RESULTS_DIR / "class_names.json", "w", encoding="utf-8") as f:
        json.dump(class_names, f, indent=2)

    print(f"\nTraining complete. Weights: {output_path}")
    print("Restart the FastAPI / Gradio app to load the new model.")


if __name__ == "__main__":
    main()
