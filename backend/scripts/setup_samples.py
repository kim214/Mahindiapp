"""
Generate realistic maize disease reference images for smart demo-mode matching.
Run: python scripts/setup_samples.py
"""

from __future__ import annotations

import io
import math
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

BACKEND_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = BACKEND_ROOT / "assets" / "reference"

# Wikimedia — use allowed thumbnail widths (330 or 440)
SAMPLE_URLS: dict[str, list[str]] = {
    "Healthy": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/4/47/Zea_mays_003.jpg/330px-Zea_mays_003.jpg",
    ],
    "Northern Corn Leaf Blight": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8e/Northern_corn_leaf_blight_%28Exserohilum_turcicum%29_on_maize_%281%29.jpg/330px-Northern_corn_leaf_blight_%28Exserohilum_turcicum%29_on_maize_%281%29.jpg",
    ],
    "Common Rust": [
        "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/Common_rust_%28Puccinia_sorghi%29_on_maize.jpg/330px-Common_rust_%28Puccinia_sorghi%29_on_maize.jpg",
    ],
}


def _leaf_base(seed: int = 0) -> Image.Image:
    rng = np.random.default_rng(seed)
    img = Image.new("RGB", (512, 512))
    px = np.zeros((512, 512, 3), dtype=np.uint8)
    for y in range(512):
        for x in range(512):
            dx, dy = (x - 256) / 256, (y - 256) / 380
            if dx * dx + dy * dy < 1.0:
                g = int(45 + 110 * (1 - dy) + rng.integers(-15, 15))
                px[y, x] = [max(20, g - 30), min(200, g), max(15, g - 40)]
            else:
                px[y, x] = [35, 90, 28]
    return Image.fromarray(px)


def _add_noise(img: Image.Image, amount: float = 8) -> Image.Image:
    arr = np.array(img).astype(np.float32)
    noise = np.random.default_rng().normal(0, amount, arr.shape)
    return Image.fromarray(np.clip(arr + noise, 0, 255).astype(np.uint8))


def download_image(url: str, dest: Path) -> bool:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MaizeHealth/1.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = resp.read()
        img = Image.open(io.BytesIO(data)).convert("RGB")
        img = img.resize((512, 512), Image.Resampling.LANCZOS)
        img.save(dest, quality=92)
        return True
    except Exception as exc:
        print(f"  Download failed: {exc}")
        return False


def gen_healthy(seed: int) -> Image.Image:
    img = _leaf_base(seed)
    draw = ImageDraw.Draw(img)
    draw.line([(256, 40), (256, 470)], fill=(35, 100, 30), width=4)
    for i in range(-4, 5):
        x_off = i * 35
        draw.line([(256, 180), (256 + x_off, 100)], fill=(40, 115, 35), width=2)
        draw.line([(256, 320), (256 + x_off, 400)], fill=(40, 115, 35), width=2)
    return _add_noise(img.filter(ImageFilter.GaussianBlur(0.8)), 5)


def gen_nclb(seed: int) -> Image.Image:
    img = _leaf_base(seed)
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    for i in range(rng.integers(6, 12)):
        y = rng.integers(70, 420)
        w = rng.integers(180, 280)
        h = rng.integers(18, 35)
        x = rng.integers(100, 512 - w)
        draw.ellipse([x, y, x + w, y + h], fill=(170, 145, 75))
        draw.ellipse([x + 5, y + 3, x + w - 5, y + h - 4], fill=(150, 125, 60))
    return _add_noise(img, 7)


def gen_gls(seed: int) -> Image.Image:
    img = _leaf_base(seed)
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    for _ in range(rng.integers(15, 25)):
        x, y = rng.integers(90, 400), rng.integers(60, 440)
        w, h = rng.integers(35, 60), rng.integers(18, 32)
        draw.rectangle([x, y, x + w, y + h], fill=(115, 125, 100))
        draw.rectangle([x + 2, y + 2, x + w - 2, y + h - 2], fill=(130, 140, 115))
    return _add_noise(img, 6)


def gen_rust(seed: int) -> Image.Image:
    img = _leaf_base(seed)
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    for _ in range(rng.integers(80, 150)):
        x, y = rng.integers(80, 430), rng.integers(50, 460)
        r = rng.integers(2, 9)
        c = (rng.integers(160, 210), rng.integers(60, 100), rng.integers(20, 45))
        draw.ellipse([x, y, x + r, y + r], fill=c)
    return _add_noise(img, 8)


def gen_msv(seed: int) -> Image.Image:
    img = _leaf_base(seed)
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    for x in range(rng.integers(120, 140), rng.integers(360, 380), rng.integers(8, 14)):
        shade = rng.integers(200, 240)
        draw.line([(x, 50), (x + rng.integers(-5, 5), 460)], fill=(shade, shade - 20, 40), width=rng.integers(1, 3))
    return _add_noise(img, 6)


def gen_armyworm(seed: int) -> Image.Image:
    img = _leaf_base(seed)
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    for _ in range(rng.integers(8, 16)):
        x, y = rng.integers(100, 380), rng.integers(70, 420)
        draw.ellipse([x, y, x + rng.integers(25, 50), y + rng.integers(15, 35)], fill=(25, 55, 20))
    # Larva body
    cx, cy = 260, 280
    draw.ellipse([cx - 60, cy - 20, cx + 60, cy + 20], fill=(70, 90, 45))
    draw.ellipse([cx - 50, cy - 12, cx - 20, cy + 12], fill=(50, 70, 35))
    for seg in range(5):
        sx = cx - 40 + seg * 20
        draw.line([(sx, cy - 15), (sx, cy + 15)], fill=(55, 75, 38), width=2)
    return _add_noise(img, 7)


def gen_earworm(seed: int) -> Image.Image:
    img = Image.new("RGB", (512, 512), (200, 170, 70))
    draw = ImageDraw.Draw(img)
    draw.ellipse([140, 80, 370, 430], fill=(230, 195, 85))
    rng = np.random.default_rng(seed)
    for i in range(10):
        angle = i * 36 + rng.integers(-5, 5)
        x = 255 + int(90 * math.cos(math.radians(angle)))
        y = 255 + int(140 * math.sin(math.radians(angle)))
        draw.ellipse([x - 12, y - 6, x + 12, y + 6], fill=(210, 175, 80))
    draw.ellipse([220, 200, 290, 260], fill=(90, 55, 25))
    draw.ellipse([235, 215, 265, 240], fill=(60, 35, 15))
    return _add_noise(img.filter(ImageFilter.GaussianBlur(0.5)), 6)


def gen_sclb(seed: int) -> Image.Image:
    img = _leaf_base(seed)
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    for _ in range(rng.integers(18, 30)):
        x, y = rng.integers(90, 400), rng.integers(55, 450)
        sz = rng.integers(12, 22)
        draw.ellipse([x, y, x + sz, y + sz - 4], fill=(195, 175, 85))
        draw.ellipse([x - 4, y - 4, x + sz + 4, y + sz], fill=(220, 200, 55))
    return _add_noise(img, 7)


GENERATORS = {
    "Healthy": gen_healthy,
    "Northern Corn Leaf Blight": gen_nclb,
    "Gray Leaf Spot": gen_gls,
    "Common Rust": gen_rust,
    "Maize Streak Virus": gen_msv,
    "Fall Armyworm": gen_armyworm,
    "Corn Earworm": gen_earworm,
    "Southern Corn Leaf Blight": gen_sclb,
}

VARIANTS_PER_CLASS = 4


def main() -> None:
    print("Setting up maize reference images...")
    cache = BACKEND_ROOT / "results" / "reference_features.json"
    if cache.exists():
        cache.unlink()

    for class_name, gen_fn in GENERATORS.items():
        class_dir = ASSETS_DIR / class_name
        class_dir.mkdir(parents=True, exist_ok=True)
        # Clear old images
        for old in class_dir.glob("*.jpg"):
            old.unlink()

        # Try downloads first
        for i, url in enumerate(SAMPLE_URLS.get(class_name, [])):
            dest = class_dir / f"real_{i + 1}.jpg"
            if download_image(url, dest):
                print(f"  Downloaded: {class_name}/{dest.name}")

        # Generate multiple variants
        for v in range(VARIANTS_PER_CLASS):
            dest = class_dir / f"sample_{v + 1}.jpg"
            img = gen_fn(seed=v * 17 + hash(class_name) % 100)
            img.save(dest, quality=92)
            print(f"  Generated: {class_name}/{dest.name}")

    total = sum(1 for _ in ASSETS_DIR.rglob("*.jpg"))
    print(f"\nDone — {total} reference images ready.")
    print("Restart Gradio/FastAPI to load improved predictions.")


if __name__ == "__main__":
    main()
