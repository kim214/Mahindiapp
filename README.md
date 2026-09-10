# MahindAI — Maize Health Assistant

MahindAI helps maize farmers **identify crop problems**, **understand symptoms**, and **get practical farming advice** — through a mobile app and a web app.

Built for East African farming contexts with support for **English** and **Swahili**.

---

## Live app

Try the web version here: **[https://mahindiapp.duckdns.org](https://mahindiapp.duckdns.org)**

- Upload a maize leaf photo for a health diagnosis  
- Chat with an AI farming assistant  
- Browse disease information, seasonal tips, and comparison tools  

---

## What this project includes

| Part | Description |
|------|-------------|
| **Android app** | Mobile UI for scan, chat, farm records, history, and insights |
| **Web app** | Browser-based diagnosis and assistant (`backend/app/`) |
| **Backend API** | REST API for the Android app (`backend/api/`) |
| **AI engine** | Image analysis, chat, and disease knowledge base (`backend/src/`) |

### Main features

- **Leaf scan** — upload or capture a photo and receive a diagnosis with confidence, severity, and treatment guidance  
- **AI chat** — ask questions about maize diseases, pests, symptoms, and farm management  
- **Disease library** — encyclopedia with symptoms, causes, treatment, and prevention  
- **Seasonal calendar & weather tips** — planting and management guidance by season  
- **Bilingual UI** — switch between English and Swahili  

### Android app modules

Authentication, home dashboard, camera scan, scan results, AI assistant, scan history, farm management, insights, and user profile.

---

## Requirements

- **Android:** Android Studio (Hedgehog or newer), JDK 17, Android SDK API 26+  
- **Backend:** Python 3.10+, pip  
- **Optional:** A trained model file in `backend/results/` (the app can run in demo mode without one)

---

## Setup — Web app (local)

1. **Clone the repository**

```bash
git clone https://github.com/kim214/Mahindiapp.git
cd Mahindiapp/backend
```

2. **Create a virtual environment and install dependencies**

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

3. **Configure environment variables**

```bash
copy .env.example .env    # Windows
# cp .env.example .env    # macOS / Linux
```

Edit `.env` and fill in your settings. **Do not commit `.env`** — it may contain private keys.

4. **Run the web app**

```bash
python app/app.py
```

Open **http://localhost:7860** in your browser.

---

## Setup — Backend API (for Android)

With the virtual environment active:

```bash
cd backend
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

API documentation: **http://localhost:8000/docs**

---

## Setup — Android app

1. Open the project folder in **Android Studio**  
2. Let Gradle sync finish  
3. Start the backend API (see above)  
4. Run on an emulator or a physical device (API 26+)

**Emulator:** the app is preconfigured to reach the backend at `http://10.0.2.2:8000/`.

**Physical device:** update the server URL in `app/src/main/java/com/maizehealth/assistant/di/NetworkModule.kt` to your computer’s local IP (same Wi‑Fi network), for example `http://192.168.1.10:8000/`.

Build from the project root:

```bash
./gradlew assembleDebug
```

---

## Project structure

```
AI-MaizeApp/
├── app/                 # Android application (Kotlin + Compose)
├── backend/
│   ├── app/             # Web UI
│   ├── api/             # REST API for mobile
│   ├── src/             # AI logic, chat, disease database
│   ├── scripts/         # Dataset and index utilities
│   └── results/         # Model files (not in git — add locally)
├── gradle/
└── README.md
```

<<<<<<< HEAD
---

## Configuration notes

- Copy `backend/.env.example` → `backend/.env` before running the backend  
- Model weights are placed in `backend/results/` on your machine or server  
- Never push secrets, API keys, or `.env` files to GitHub  

For more backend details, see [`backend/README.md`](backend/README.md).

---


<<<<<<< HEAD
Final-year / research project — AI-powered precision agriculture for maize farmers.
=======

>>>>>>> 844bd47f6b428e1bbbfc5e554b560e58df064f08
=======
>>>>>>> dff89424f9936ee26fb2f1d22d03797d3cf86de4
