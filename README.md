# Maize Health — AI-Powered Maize Health Assistant

An intelligent Android application that helps maize farmers identify diseases, pests, and crop health issues using computer vision and AI — designed like a commercial product, not just a demo.

## Live demo

**Web app (Gradio):** [https://mahindiapp.duckdns.org](https://mahindiapp.duckdns.org)

- AI chat in **English** and **Swahili**
- Leaf **scan** with CNN disease detection
- Hosted on **Google Cloud** with **Ollama** (no local PC required)

## Features

### 9 Application Modules (from product spec)

| Module | Screens |
|--------|---------|
| **Authentication** | Splash, Welcome, Login, Register, Forgot Password, Email Verification, Profile Setup |
| **Home Dashboard** | Farm status, weather, quick actions, recent scans |
| **Camera / Scan** | Google Lens-style overlay, multi-step AI analysis animation |
| **Scan Results** | Confidence, severity, tabs (Overview, Symptoms, Causes, Treatment, Prevention, AI Advice) |
| **AI Assistant** | ChatGPT-style agronomist chat with image upload support |
| **Scan History** | Timeline of past diagnoses |
| **Farm Management** | Multiple fields with GPS, variety, growth stage |
| **Insights** | Disease/pest/health trend charts, yield estimates, monthly reports |
| **Profile** | User info, settings, logout |

## Design

- **Theme:** Green · White · Dark Green with Maize Gold accents
- **Style:** Material Design 3, inspired by Google Lens + Plantix
- **Architecture:** Clean Architecture — UI → ViewModel → Repository → API

## Tech Stack

- **Kotlin** + **Jetpack Compose** + **Material 3**
- **Hilt** (dependency injection)
- **Retrofit** (API-ready networking)
- **Navigation Compose**
- **Coil** (image loading — ready for camera integration)
- **DataStore** (preferences — ready for auth tokens)

## Getting Started

1. Open the project in **Android Studio Hedgehog** or newer
2. Sync Gradle
3. Run on an emulator or physical device (API 26+)

```bash
# From project root (after Gradle sync)
./gradlew assembleDebug
```

## Backend & AI (Python)

The `backend/` folder contains the full AI stack:

- **Gradio web app** — diagnosis, encyclopedia, seasonal calendar, weather tips
- **FastAPI REST API** — powers the Android app
- **EfficientNet-B0** classifier with demo mode (no weights required)

### Setup & Run

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

# Gradio UI (browser)
python app/app.py              # → http://localhost:7860

# FastAPI for Android
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

See [`backend/README.md`](backend/README.md) for training instructions and full API docs.

### Android ↔ Backend

`NetworkModule.kt` points to `http://10.0.2.2:8000/` (emulator → host localhost). Start FastAPI before launching the app. The repository falls back to mock data if the backend is unreachable.

## Backend Integration

The frontend is API-ready and connected to the Python backend:

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/auth/login` | User login |
| POST | `/auth/register` | Registration |
| GET | `/user/profile` | Load profile |
| POST | `/scan/image` | Upload image for AI analysis |
| GET | `/scan/history` | Previous scans |
| GET/POST | `/fields` | Farm field management |
| GET | `/reports` | Analytics & insights |
| POST | `/chat` | AI assistant messages |

Replace `BASE_URL` in `NetworkModule.kt` for production deployment.

## Project Structure

```
AI-MaizeApp/
├── backend/          # Python AI + FastAPI + Gradio
│   ├── api/
│   ├── app/
│   ├── src/
│   └── results/
├── app/src/main/java/com/maizehealth/assistant/
├── presentation/     # UI screens & ViewModels
│   ├── auth/
│   ├── home/
│   ├── scan/
│   ├── assistant/
│   ├── history/
│   ├── farm/
│   ├── insights/
│   └── profile/
├── ui/
│   ├── theme/        # Colors, typography
│   └── components/   # Reusable UI components
├── data/
│   ├── remote/       # Retrofit API interfaces
│   └── repository/   # Data layer
├── domain/model/     # Domain models
├── navigation/       # Nav graph & routes
└── di/               # Hilt modules
```

## License

Final-year / research project — AI-Powered Precision Agriculture for Maize Farmers.
