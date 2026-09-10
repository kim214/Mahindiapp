"""
Download hero and UI background images from Wikimedia Commons (CC-licensed).
Run: python scripts/download_ui_assets.py
"""

from __future__ import annotations

import urllib.request
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
UI_DIR = BACKEND_ROOT / "assets" / "ui"

# Wikimedia thumbnail URLs — agriculture / maize / East Africa themed
ASSETS: dict[str, str] = {
    "hero_field.jpg": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4a/"
        "Maiz_Crops_at_Sunset_%285566632774%29.jpg/1280px-Maiz_Crops_at_Sunset_%285566632774%29.jpg"
    ),
    "hero_farmer.jpg": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/"
        "Maize_farmer.jpg/960px-Maize_farmer.jpg"
    ),
    "hero_kenya.jpg": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0e/"
        "CSIRO_ScienceImage_4316_Equatorial_rainforest_is_the_backdrop_to_a_village_"
        "surrounded_by_a_maize_crop_in_Kenya_Africa_1981.jpg/1280px-CSIRO_ScienceImage_4316_"
        "Equatorial_rainforest_is_the_backdrop_to_a_village_surrounded_by_a_maize_crop_in_Kenya_Africa_1981.jpg"
    ),
    "leaf_closeup.jpg": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/"
        "Common_rust_%28Puccinia_sorghi%29_on_maize.jpg/800px-Common_rust_%28Puccinia_sorghi%29_on_maize.jpg"
    ),
    "farm_ghana.jpg": (
        "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/"
        "Farm_of_maize_-_Ketu_south.jpg/1280px-Farm_of_maize_-_Ketu_south.jpg"
    ),
}


def download(name: str, url: str) -> bool:
    dest = UI_DIR / name
    if dest.exists() and dest.stat().st_size > 5000:
        print(f"  skip (exists): {name}")
        return True
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MaizeHealth/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            dest.write_bytes(resp.read())
        print(f"  saved: {name} ({dest.stat().st_size // 1024} KB)")
        return True
    except Exception as exc:
        print(f"  failed: {name} — {exc}")
        return False


def main() -> None:
    UI_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Downloading UI assets to {UI_DIR}")
    ok = sum(download(n, u) for n, u in ASSETS.items())
    print(f"\nDone — {ok}/{len(ASSETS)} images ready")


if __name__ == "__main__":
    main()
