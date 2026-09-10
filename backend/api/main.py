"""
FastAPI backend for Maize Health Android app.
Run: uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

import base64
import io
import sys
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ConfigDict
from PIL import Image

# Allow imports from src/
BACKEND_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = BACKEND_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

from env_loader import load_env  # noqa: E402

load_env(BACKEND_ROOT)

from disease_db import MAIZE_DISEASES, get_disease, list_disease_names  # noqa: E402
from predict import get_predictor  # noqa: E402
from plant_validator import PlantValidationError  # noqa: E402
from swahili_chatbot import get_chatbot  # noqa: E402
from translations import LANG_EN, LANG_SW  # noqa: E402

app = FastAPI(
    title="Maize Health AI API",
    description="Backend for the Maize Health Android assistant",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── In-memory store (replace with DB in production) ──────────────────────────

_last_scan: Dict | None = None

_scan_history: List[Dict] = [
    {
        "id": "1",
        "title": "Northern Corn Leaf Blight",
        "date": "July 5",
        "status": "DISEASE",
        "confidence": 0.92,
        "fieldName": "North Field",
    },
    {
        "id": "2",
        "title": "Healthy",
        "date": "July 2",
        "status": "HEALTHY",
        "confidence": 0.98,
        "fieldName": "East Field",
    },
    {
        "id": "3",
        "title": "Fall Armyworm",
        "date": "June 29",
        "status": "PEST",
        "confidence": 0.87,
        "fieldName": "North Field",
    },
]

_fields: List[Dict] = [
    {
        "id": "1",
        "name": "North Field",
        "acres": "2.5",
        "gps": "-0.3031, 36.0800",
        "plantingDate": "March 15, 2026",
        "variety": "H614D",
        "growthStage": "Vegetative",
        "healthPercent": 94,
    },
    {
        "id": "2",
        "name": "East Field",
        "acres": "1.8",
        "gps": "-0.3045, 36.0815",
        "plantingDate": "March 20, 2026",
        "variety": "DK8031",
        "growthStage": "Tasseling",
        "healthPercent": 98,
    },
]

# ── Pydantic models (match Android domain models) ────────────────────────────


class LoginRequest(BaseModel):
    email: str
    password: str


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str


class User(BaseModel):
    id: str = "1"
    name: str = "Nathan"
    email: str = "nathan@farm.co.ke"
    phone: str = "+254 712 345 678"
    county: str = "Nakuru"
    language: str = "English"
    farmSize: str = "5 acres"
    farmerType: str = "Smallholder"


class WeatherInfo(BaseModel):
    temperature: str = "24°C"
    condition: str = "Partly Cloudy"
    humidity: str = "65%"
    icon: str = "sunny"


class FarmStatus(BaseModel):
    healthyPlantsPercent: int = 96
    diseaseAlerts: int = 2
    pestAlerts: int = 1
    riskLevel: str = "LOW"
    weather: WeatherInfo = Field(default_factory=WeatherInfo)


class ScanResult(BaseModel):
    id: str = ""
    diseaseName: str = ""
    confidence: float = 0.0
    severity: str = "MILD"
    affectedArea: str = ""
    riskLevel: str = "LOW"
    imageUrl: str = ""
    overview: str = ""
    symptoms: List[str] = Field(default_factory=list)
    causes: List[str] = Field(default_factory=list)
    treatment: List[str] = Field(default_factory=list)
    prevention: List[str] = Field(default_factory=list)
    aiAdvice: str = ""
    scannedAt: str = ""
    fieldName: str = "North Field"


class ScanHistoryItem(BaseModel):
    id: str
    title: str
    date: str
    status: str
    confidence: float = 0.0
    fieldName: str = ""


class FarmField(BaseModel):
    id: str = ""
    name: str = ""
    acres: str = ""
    gps: str = ""
    plantingDate: str = ""
    variety: str = ""
    growthStage: str = ""
    healthPercent: int = 0


class TrendPoint(BaseModel):
    label: str
    value: float


class InsightData(BaseModel):
    diseaseTrend: List[TrendPoint] = Field(default_factory=list)
    pestTrend: List[TrendPoint] = Field(default_factory=list)
    healthyTrend: List[TrendPoint] = Field(default_factory=list)
    estimatedYield: str = "8.2 tons/acre"
    monthlyReport: str = ""


class ChatRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    message: str
    language: str = "en"
    disease_name: Optional[str] = Field(None, alias="diseaseName")
    confidence: Optional[float] = None
    severity: Optional[str] = None
    disease_type: Optional[str] = Field(None, alias="diseaseType")
    overview: Optional[str] = None
    ai_advice: Optional[str] = Field(None, alias="aiAdvice")
    treatment: Optional[List[str]] = None
    prevention: Optional[List[str]] = None
    symptoms: Optional[List[str]] = None


class ChatResponse(BaseModel):
    response: str
    detected_language: str = "en"
    response_language: str = "en"
    confidence: float = 0.0
    source: str = "default"


class ScanImageRequest(BaseModel):
    image: str = ""
    fieldName: str = "North Field"


# ── Helpers ────────────────────────────────────────────────────────────────────


def decode_image(b64: str) -> Optional[Image.Image]:
    if not b64 or not b64.strip():
        return None
    try:
        raw = b64.split(",")[-1] if "," in b64 else b64
        data = base64.b64decode(raw)
        return Image.open(io.BytesIO(data)).convert("RGB")
    except Exception:
        return None


def prediction_to_scan_result(pred: Dict, field_name: str = "North Field") -> ScanResult:
    now = datetime.now().strftime("%b %d, %I:%M %p")
    return ScanResult(
        id=f"scan_{uuid.uuid4().hex[:12]}",
        diseaseName=pred["disease_name"],
        confidence=float(pred["confidence"]),
        severity=pred["severity"],
        affectedArea=pred.get("affected_area", ""),
        riskLevel=pred["risk_level"],
        overview=pred["overview"],
        symptoms=pred["symptoms"],
        causes=pred["causes"],
        treatment=pred["treatment"],
        prevention=pred["prevention"],
        aiAdvice=pred["ai_advice"],
        scannedAt=now,
        fieldName=field_name,
    )


def _store_last_scan(pred: Dict) -> Dict:
    global _last_scan
    from scan_context import ScanContext

    _last_scan = ScanContext.from_prediction(pred).to_dict()
    return _last_scan


def _scan_context_from_request(req: ChatRequest) -> dict | None:
    if req.disease_name:
        return {
            "disease_name": req.disease_name,
            "confidence": req.confidence or 0.0,
            "severity": req.severity or "",
            "disease_type": req.disease_type or "",
            "overview": req.overview or "",
            "ai_advice": req.ai_advice or "",
            "treatment": req.treatment or [],
            "prevention": req.prevention or [],
            "symptoms": req.symptoms or [],
        }
    return _last_scan


def chat_response(message: str, language: str = "en", scan_context: dict | None = None) -> dict:
    lang = LANG_SW if language.lower() in ("sw", "kiswahili", "swahili") else LANG_EN
    return get_chatbot().chat(message, lang=lang, scan_context=scan_context)


# ── Routes ───────────────────────────────────────────────────────────────────


@app.get("/")
def root():
    predictor = get_predictor()
    return {
        "service": "Maize Health AI API",
        "version": "1.0.0",
        "model_mode": "demo" if predictor.demo_mode else "trained",
        "classes": list_disease_names(),
        "endpoints": [
            "POST /auth/login",
            "POST /auth/register",
            "GET /user/profile",
            "GET /dashboard/status",
            "POST /scan/image",
            "POST /scan/upload",
            "GET /scan/history",
            "GET /fields",
            "POST /fields",
            "GET /reports",
            "POST /chat",
            "GET /health",
        ],
    }


@app.get("/health")
def health():
    predictor = get_predictor()
    return {"status": "ok", "demo_mode": predictor.demo_mode}


@app.get("/health/ai")
def health_ai():
    from ollama_client import get_ollama_status

    return get_ollama_status()


@app.post("/auth/login", response_model=User)
def login(req: LoginRequest):
    return User(email=req.email, name=req.email.split("@")[0].title())


@app.post("/auth/register", response_model=User)
def register(req: RegisterRequest):
    return User(name=req.name, email=req.email)


@app.get("/user/profile", response_model=User)
def profile():
    return User()


@app.get("/dashboard/status", response_model=FarmStatus)
def dashboard_status():
    return FarmStatus()


def _scan_rejection_http(exc: PlantValidationError) -> HTTPException:
    return HTTPException(
        status_code=422,
        detail={
            "code": exc.code,
            "message": exc.message_en,
            "message_sw": exc.message_sw,
            "details": exc.details,
        },
    )


@app.post("/scan/image", response_model=ScanResult)
def scan_image(body: ScanImageRequest):
    predictor = get_predictor()
    image = decode_image(body.image)

    if image is None:
        raise HTTPException(status_code=400, detail="Invalid or empty image data.")

    try:
        pred = predictor.predict(image)
    except PlantValidationError as exc:
        raise _scan_rejection_http(exc) from exc

    result = prediction_to_scan_result(pred, body.fieldName)
    _store_last_scan(pred)

    _scan_history.insert(
        0,
        {
            "id": result.id,
            "title": result.diseaseName,
            "date": datetime.now().strftime("%b %d"),
            "status": pred["scan_status"],
            "confidence": result.confidence,
            "fieldName": result.fieldName,
        },
    )
    return result


@app.post("/scan/upload", response_model=ScanResult)
async def scan_upload(
    file: UploadFile = File(...),
    fieldName: str = "North Field",
):
    """Multipart image upload — useful for Swagger UI and web testing."""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    raw = await file.read()
    try:
        image = Image.open(io.BytesIO(raw)).convert("RGB")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid image: {exc}") from exc

    predictor = get_predictor()
    try:
        pred = predictor.predict(image)
    except PlantValidationError as exc:
        raise _scan_rejection_http(exc) from exc
    result = prediction_to_scan_result(pred, fieldName)
    _store_last_scan(pred)

    _scan_history.insert(
        0,
        {
            "id": result.id,
            "title": result.diseaseName,
            "date": datetime.now().strftime("%b %d"),
            "status": pred["scan_status"],
            "confidence": result.confidence,
            "fieldName": result.fieldName,
        },
    )
    return result


@app.get("/scan/history", response_model=List[ScanHistoryItem])
def scan_history():
    return [ScanHistoryItem(**item) for item in _scan_history]


@app.get("/fields", response_model=List[FarmField])
def get_fields():
    return [FarmField(**f) for f in _fields]


@app.post("/fields", response_model=FarmField)
def add_field(field: FarmField):
    if not field.id:
        field.id = str(len(_fields) + 1)
    _fields.append(field.model_dump())
    return field


@app.get("/reports", response_model=InsightData)
def reports():
    return InsightData(
        diseaseTrend=[
            TrendPoint(label="Jan", value=2),
            TrendPoint(label="Feb", value=1),
            TrendPoint(label="Mar", value=3),
            TrendPoint(label="Apr", value=2),
            TrendPoint(label="May", value=4),
            TrendPoint(label="Jun", value=3),
            TrendPoint(label="Jul", value=2),
        ],
        pestTrend=[
            TrendPoint(label="Jan", value=1),
            TrendPoint(label="Feb", value=0),
            TrendPoint(label="Mar", value=2),
            TrendPoint(label="Apr", value=1),
            TrendPoint(label="May", value=3),
            TrendPoint(label="Jun", value=2),
            TrendPoint(label="Jul", value=1),
        ],
        healthyTrend=[
            TrendPoint(label="Jan", value=88),
            TrendPoint(label="Feb", value=90),
            TrendPoint(label="Mar", value=87),
            TrendPoint(label="Apr", value=91),
            TrendPoint(label="May", value=89),
            TrendPoint(label="Jun", value=94),
            TrendPoint(label="Jul", value=96),
        ],
        estimatedYield="8.2 tons/acre",
        monthlyReport=(
            "Your crops show strong health this month. Disease incidents decreased "
            "by 15% compared to last month. Continue scouting for armyworm during "
            "the vegetative stage."
        ),
    )


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    ctx = _scan_context_from_request(req)
    result = chat_response(req.message, req.language, scan_context=ctx)
    return ChatResponse(**result)


@app.get("/diseases")
def diseases():
    return {
        name: {
            "type": info.type.value,
            "pathogen": info.pathogen,
            "severity": info.severity.value,
            "urgency": info.urgency.value,
            "symptoms": info.symptoms,
        }
        for name, info in MAIZE_DISEASES.items()
    }
