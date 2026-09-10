# Maize Health AI — Python Backend

AI disease/pest detection backend for the Maize Health Android app.

## Quick Start

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

## Run Gradio Web App

Interactive diagnosis UI with encyclopedia, seasonal calendar, and comparison tools:

```bash
cd backend
python app/app.py
```

Open **http://localhost:7860** in your browser.

## Run FastAPI (Android Integration)

```bash
cd backend
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: **http://localhost:8000/docs**

### Connect Android App

1. Start FastAPI on your PC (port 8000).
2. `NetworkModule.kt` is preconfigured with `http://10.0.2.2:8000/` for the Android emulator.
3. For a **physical device**, change `BASE_URL` to your PC's LAN IP (e.g. `http://192.168.1.10:8000/`).
4. Run the Android app — it calls the API and falls back to mock data if the backend is offline.

## Maize Disease Classes

| Class | Type |
|-------|------|
| Healthy | Health |
| Northern Corn Leaf Blight | Fungal |
| Gray Leaf Spot | Fungal |
| Common Rust | Fungal |
| Maize Streak Virus | Viral |
| Fall Armyworm | Pest |
| Corn Earworm | Pest |
| Southern Corn Leaf Blight | Fungal |

## Train Your Own Model

1. Organize images in ImageFolder layout:

```
backend/data/maize/
├── train/
│   ├── Healthy/
│   ├── Northern Corn Leaf Blight/
│   ├── Gray Leaf Spot/
│   └── ...
└── val/
    ├── Healthy/
    └── ...
```

2. Train:

```bash
cd backend
python src/train.py --data-dir data/maize --epochs 15 --batch-size 32
```

3. Weights are saved to `results/maize_efficientnet_b0.pth`. Restart Gradio/FastAPI to load them.

### Training Options

| Flag | Default | Description |
|------|---------|-------------|
| `--data-dir` | `data/maize` | Dataset root |
| `--epochs` | `15` | Training epochs |
| `--batch-size` | `32` | Batch size |
| `--lr` | `1e-4` | Learning rate |
| `--freeze-backbone` | off | Train classifier head only |

## Demo Mode

Without trained weights, both Gradio and FastAPI run in **demo mode** — predictions are deterministic based on image content and use the full maize disease knowledge base for recommendations.

## Project Layout

```
backend/
├── api/
│   └── main.py          # FastAPI REST API (Android)
├── app/
│   └── app.py           # Gradio web UI
├── src/
│   ├── disease_db.py    # Maize disease knowledge base
│   ├── predict.py       # MaizePredictor (EfficientNet-B0)
│   └── train.py         # Training script
├── results/
│   ├── class_names.json
│   └── maize_efficientnet_b0.pth  # (after training)
├── data/maize/          # Your training dataset (you create this)
└── requirements.txt
```

## API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/scan/image` | Upload base64 image → ScanResult |
| POST | `/chat` | AI agronomist chat |
| GET | `/dashboard/status` | Farm dashboard stats |
| GET | `/scan/history` | Past scans |
| GET | `/fields` | Farm fields |
| GET | `/reports` | Insights & trends |
| POST | `/auth/login` | Login (mock) |
| GET | `/health` | Service health check |
