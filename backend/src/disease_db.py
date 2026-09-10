"""
Maize disease and pest knowledge base.
Used by Gradio UI, FastAPI responses, and demo-mode predictions.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class DiseaseType(str, Enum):
    HEALTH = "health"
    FUNGAL = "fungal"
    VIRAL = "viral"
    BACTERIAL = "bacterial"
    PEST = "pest"
    NUTRIENT = "nutrient"


class SeverityLevel(str, Enum):
    NONE = "None"
    MILD = "Mild"
    MODERATE = "Moderate"
    SEVERE = "Severe"


class Urgency(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


@dataclass
class DiseaseInfo:
    name: str
    type: DiseaseType
    pathogen: str
    severity: SeverityLevel
    urgency: Urgency
    symptoms: List[str]
    causes: List[str]
    treatment: List[str]
    prevention: List[str]
    overview: str
    affected_area_hint: str = "Varies by stage"
    scan_status: str = "DISEASE"  # HEALTHY | DISEASE | PEST
    risk_level: str = "MEDIUM"  # LOW | MEDIUM | HIGH
    seasonal_peak: List[str] = field(default_factory=list)
    favorable_conditions: List[str] = field(default_factory=list)


MAIZE_DISEASES: Dict[str, DiseaseInfo] = {
    "Healthy": DiseaseInfo(
        name="Healthy",
        type=DiseaseType.HEALTH,
        pathogen="None",
        severity=SeverityLevel.NONE,
        urgency=Urgency.LOW,
        symptoms=[
            "Uniform green leaf color",
            "No lesions, holes, or streaking",
            "Strong upright growth",
            "Normal tassel and ear development",
        ],
        causes=["Good agronomic practices", "Balanced nutrition", "Adequate moisture"],
        treatment=["Continue current management", "Monitor weekly during rainy season"],
        prevention=[
            "Use certified seed",
            "Maintain soil fertility",
            "Scout fields regularly",
            "Rotate crops where possible",
        ],
        overview=(
            "Your maize plants appear healthy with no significant disease or pest "
            "symptoms detected. Continue regular scouting and maintain good field hygiene."
        ),
        affected_area_hint="No damage detected",
        scan_status="HEALTHY",
        risk_level="LOW",
        seasonal_peak=["Year-round with good management"],
        favorable_conditions=["Balanced rainfall", "Proper spacing", "Timely weeding"],
    ),
    "Northern Corn Leaf Blight": DiseaseInfo(
        name="Northern Corn Leaf Blight",
        type=DiseaseType.FUNGAL,
        pathogen="Exserohilum turcicum",
        severity=SeverityLevel.MODERATE,
        urgency=Urgency.HIGH,
        symptoms=[
            "Long elliptical gray-green lesions on leaves",
            "Lesions turn tan with dark borders",
            "Starts on lower leaves, spreads upward",
            "Severe cases cause premature leaf death",
        ],
        causes=[
            "Fungal pathogen Exserohilum turcicum",
            "High humidity and moderate temperatures (18–27°C)",
            "Infected crop residue from previous season",
            "Susceptible maize varieties",
        ],
        treatment=[
            "Apply fungicide (Mancozeb or Propiconazole)",
            "Remove and destroy infected plant debris",
            "Improve field drainage",
            "Apply treatment within 7 days for best results",
        ],
        prevention=[
            "Plant resistant maize varieties (e.g. H614D, SC Duma)",
            "Rotate crops annually",
            "Ensure proper plant spacing for airflow",
            "Monitor fields weekly during rainy season",
        ],
        overview=(
            "Northern Corn Leaf Blight is a fungal disease caused by Exserohilum turcicum. "
            "It appears as long, elliptical gray-green lesions on leaves and can reduce "
            "yield significantly if left untreated."
        ),
        affected_area_hint="10–25% of leaf surface",
        scan_status="DISEASE",
        risk_level="MEDIUM",
        seasonal_peak=["Long rains (Mar–May)", "Short rains (Oct–Dec)"],
        favorable_conditions=["High humidity", "Moderate temps", "Crop residue on soil"],
    ),
    "Gray Leaf Spot": DiseaseInfo(
        name="Gray Leaf Spot",
        type=DiseaseType.FUNGAL,
        pathogen="Cercospora zeae-maydis",
        severity=SeverityLevel.MODERATE,
        urgency=Urgency.HIGH,
        symptoms=[
            "Rectangular gray to tan lesions bounded by leaf veins",
            "Lesions run parallel to leaf midrib",
            "Lower leaves affected first",
            "Premature leaf senescence in severe infections",
        ],
        causes=[
            "Fungal pathogen Cercospora zeae-maydis",
            "Continuous maize cropping",
            "Warm humid conditions",
            "Minimum tillage leaving infected residue",
        ],
        treatment=[
            "Apply strobilurin or triazole fungicides at early symptom onset",
            "Remove heavily infected lower leaves where practical",
            "Improve air circulation through proper spacing",
        ],
        prevention=[
            "Crop rotation with non-host crops",
            "Use tolerant hybrids",
            "Bury crop residue through tillage",
            "Avoid excessive nitrogen fertilization",
        ],
        overview=(
            "Gray Leaf Spot is a common fungal disease in humid maize-growing regions. "
            "Rectangular lesions reduce photosynthetic area and can cause significant yield loss."
        ),
        affected_area_hint="15–30% of leaf surface",
        scan_status="DISEASE",
        risk_level="MEDIUM",
        seasonal_peak=["Mid to late growing season", "Humid months"],
        favorable_conditions=["Continuous maize", "High humidity", "Warm nights"],
    ),
    "Common Rust": DiseaseInfo(
        name="Common Rust",
        type=DiseaseType.FUNGAL,
        pathogen="Puccinia sorghi",
        severity=SeverityLevel.MILD,
        urgency=Urgency.MEDIUM,
        symptoms=[
            "Small circular to elongate reddish-brown pustules",
            "Pustules on both leaf surfaces",
            "Yellow halos around pustules",
            "Leaves may turn yellow and dry in severe cases",
        ],
        causes=[
            "Fungal pathogen Puccinia sorghi",
            "Cool to moderate temperatures (16–25°C)",
            "High humidity and dew",
            "Wind-borne urediniospores from distant fields",
        ],
        treatment=[
            "Apply fungicide if rust appears before tasseling",
            "Scout neighboring fields for early warning",
            "Remove volunteer maize plants",
        ],
        prevention=[
            "Plant rust-resistant varieties",
            "Avoid late planting in rust-prone areas",
            "Monitor weather for cool humid periods",
        ],
        overview=(
            "Common Rust produces distinctive rust-colored pustules on maize leaves. "
            "While often mild, severe infections before flowering can reduce yield."
        ),
        affected_area_hint="5–20% of leaf surface",
        scan_status="DISEASE",
        risk_level="LOW",
        seasonal_peak=["Cooler months", "Early crop stages"],
        favorable_conditions=["Cool nights", "Heavy dew", "Moderate temperatures"],
    ),
    "Maize Streak Virus": DiseaseInfo(
        name="Maize Streak Virus",
        type=DiseaseType.VIRAL,
        pathogen="Maize streak virus (MSV) — transmitted by leafhoppers",
        severity=SeverityLevel.SEVERE,
        urgency=Urgency.CRITICAL,
        symptoms=[
            "Fine yellow streaks along leaf veins",
            "Stunted plant growth",
            "Narrow, twisted leaves in young plants",
            "Poor ear formation or no grain fill",
        ],
        causes=[
            "Maize streak virus transmitted by Cicadulina leafhoppers",
            "Early season infection most damaging",
            "Volunteer maize and grassy weeds as reservoirs",
            "Susceptible open-pollinated varieties",
        ],
        treatment=[
            "No cure — rogue and destroy infected plants early",
            "Control leafhopper vectors with approved insecticides",
            "Replant severely affected areas if still early season",
        ],
        prevention=[
            "Plant MSV-resistant hybrids (e.g. SC Duma 43, H513)",
            "Early planting to escape peak leafhopper populations",
            "Remove volunteer maize and grassy weeds",
            "Use clean certified seed",
        ],
        overview=(
            "Maize Streak Virus is one of the most destructive viral diseases in East Africa. "
            "Yellow streaking along veins indicates infection; early detection and vector "
            "control are critical."
        ),
        affected_area_hint="Whole plant affected",
        scan_status="DISEASE",
        risk_level="HIGH",
        seasonal_peak=["Early rains", "First 6 weeks after emergence"],
        favorable_conditions=["Leafhopper presence", "Early infection", "Susceptible varieties"],
    ),
    "Fall Armyworm": DiseaseInfo(
        name="Fall Armyworm",
        type=DiseaseType.PEST,
        pathogen="Spodoptera frugiperda (larvae)",
        severity=SeverityLevel.SEVERE,
        urgency=Urgency.CRITICAL,
        symptoms=[
            "Ragged holes and window-pane feeding on leaves",
            "Frass (insect droppings) in leaf whorl",
            "Damage to tassels and ears",
            "Larvae visible in whorl (green/brown with inverted Y on head)",
        ],
        causes=[
            "Invasive pest Spodoptera frugiperda",
            "Warm temperatures favor rapid reproduction",
            "Moths migrate from neighboring fields",
            "Late-planted maize more vulnerable",
        ],
        treatment=[
            "Apply appropriate insecticide when larvae are small (<3 cm)",
            "Hand-pick larvae from whorl in small plots",
            "Use biological controls (Bt products, parasitoids) where available",
            "Treat at dawn or dusk when larvae are active in whorl",
        ],
        prevention=[
            "Scout twice weekly during vegetative stage",
            "Early planting to reduce pressure",
            "Push-pull intercropping with Desmodium",
            "Monitor pheromone traps at field edges",
        ],
        overview=(
            "Fall Armyworm is a major invasive pest affecting maize across Africa. "
            "Larvae feed inside the whorl causing severe defoliation and ear damage."
        ),
        affected_area_hint="Whorl and upper leaves",
        scan_status="PEST",
        risk_level="HIGH",
        seasonal_peak=["Warm rainy seasons", "Year-round in lowland tropics"],
        favorable_conditions=["Warm weather", "Young maize", "Late planting"],
    ),
    "Corn Earworm": DiseaseInfo(
        name="Corn Earworm",
        type=DiseaseType.PEST,
        pathogen="Helicoverpa zea (larvae)",
        severity=SeverityLevel.MODERATE,
        urgency=Urgency.HIGH,
        symptoms=[
            "Holes at tip of ear with frass",
            "Damaged kernels on ear",
            "Silk clipping reducing pollination",
            "Larvae pinkish-brown with longitudinal stripes",
        ],
        causes=[
            "Helicoverpa zea moths laying eggs on silks",
            "Late-planted maize overlapping with moth flights",
            "Adjacent host crops (tomato, cotton, sorghum)",
        ],
        treatment=[
            "Apply insecticide at silk emergence if threshold exceeded",
            "Use Bt maize where approved",
            "Harvest promptly to limit damage",
        ],
        prevention=[
            "Plant early to avoid peak moth populations",
            "Scout silks during flowering",
            "Maintain field sanitation after harvest",
        ],
        overview=(
            "Corn Earworm (also called maize earworm) damages ears during the reproductive "
            "stage, reducing grain quality and yield through direct kernel feeding."
        ),
        affected_area_hint="Ear tip and kernels",
        scan_status="PEST",
        risk_level="MEDIUM",
        seasonal_peak=["Silking to grain fill", "Late season"],
        favorable_conditions=["Silk emergence", "Warm nights", "Mixed cropping systems"],
    ),
    "Southern Corn Leaf Blight": DiseaseInfo(
        name="Southern Corn Leaf Blight",
        type=DiseaseType.FUNGAL,
        pathogen="Cochliobolus heterostrophus (Bipolaris maydis)",
        severity=SeverityLevel.MODERATE,
        urgency=Urgency.HIGH,
        symptoms=[
            "Small tan lesions with yellow halos",
            "Lesions coalesce into large blighted areas",
            "Can affect leaves, sheaths, and husks",
            "Rapid spread in warm humid weather",
        ],
        causes=[
            "Fungal pathogen Bipolaris maydis",
            "Warm humid conditions (24–30°C)",
            "Susceptible cytoplasm (T-cytoplasm historically)",
            "Infected residue and seed",
        ],
        treatment=[
            "Apply fungicide at first sign of lesions",
            "Remove severely infected plants from small plots",
            "Avoid working in wet fields to limit spread",
        ],
        prevention=[
            "Use resistant hybrids with normal cytoplasm",
            "Rotate crops",
            "Use certified disease-free seed",
            "Manage crop residue",
        ],
        overview=(
            "Southern Corn Leaf Blight causes tan lesions that can spread rapidly in warm "
            "humid conditions, reducing leaf area and yield potential."
        ),
        affected_area_hint="10–40% of leaf surface",
        scan_status="DISEASE",
        risk_level="MEDIUM",
        seasonal_peak=["Warm humid periods", "Mid growing season"],
        favorable_conditions=["Warm temps", "High humidity", "Susceptible varieties"],
    ),
    # ── User dataset classes (dataset/data/) ──────────────────────────────────
    "Stalk Borer": DiseaseInfo(
        name="Stalk Borer",
        type=DiseaseType.PEST,
        pathogen="Busseola fusca / Chilo partellus (larvae)",
        severity=SeverityLevel.MODERATE,
        urgency=Urgency.HIGH,
        symptoms=["Holes in stem", "Dead heart in young plants", "Broken tassels", "Frass inside stalk"],
        causes=["Stem borer larvae tunneling into maize stalks", "Late planting increases risk"],
        treatment=["Apply granular insecticide to leaf whorls", "Remove and destroy affected plants", "Use Bt maize where available"],
        prevention=["Early planting", "Crop rotation", "Remove crop residue after harvest"],
        overview="Stalk borers tunnel into maize stems causing dead hearts and broken plants, reducing yield significantly.",
        affected_area_hint="Stem and whorl",
        scan_status="PEST",
        risk_level="MEDIUM",
        seasonal_peak=["Rainy season", "Vegetative stage"],
        favorable_conditions=["Late planting", "Previous crop residue"],
    ),
    "Herbicide Burn": DiseaseInfo(
        name="Herbicide Burn",
        type=DiseaseType.NUTRIENT,
        pathogen="Chemical injury (herbicide drift or overdose)",
        severity=SeverityLevel.MODERATE,
        urgency=Urgency.MEDIUM,
        symptoms=["Chlorosis and necrosis along leaf edges", "Distorted new growth", "Uniform damage pattern across field"],
        causes=["Herbicide spray drift", "Over-application", "Wrong herbicide for maize stage"],
        treatment=["Irrigate field to dilute chemical if recent application", "Do not re-spray; monitor recovery", "Consult agronomist for severe cases"],
        prevention=["Calibrate sprayer correctly", "Avoid spraying in windy conditions", "Follow label rates strictly"],
        overview="Herbicide burn causes chemical injury to maize leaves, often showing as edge burn or distorted growth.",
        affected_area_hint="Leaf margins and new growth",
        scan_status="DISEASE",
        risk_level="MEDIUM",
    ),
    "Nitrogen Deficiency": DiseaseInfo(
        name="Nitrogen Deficiency",
        type=DiseaseType.NUTRIENT,
        pathogen="Insufficient available nitrogen in soil",
        severity=SeverityLevel.MILD,
        urgency=Urgency.MEDIUM,
        symptoms=["General yellowing starting from leaf tips", "Stunted plant growth", "Pale green to yellow older leaves"],
        causes=["Low soil nitrogen", "Leaching during heavy rains", "Insufficient fertilizer application"],
        treatment=["Apply top-dress CAN or urea at recommended rate", "Split nitrogen application across growth stages"],
        prevention=["Soil test before planting", "Apply DAP at planting + top-dress at knee height", "Use nitrogen-fixing rotations"],
        overview="Nitrogen deficiency causes yellowing of older leaves and stunted maize growth, reducing yield potential.",
        affected_area_hint="Lower leaves first",
        scan_status="DISEASE",
        risk_level="LOW",
    ),
    "Zinc Deficiency": DiseaseInfo(
        name="Zinc Deficiency",
        type=DiseaseType.NUTRIENT,
        pathogen="Insufficient zinc availability in soil",
        severity=SeverityLevel.MILD,
        urgency=Urgency.MEDIUM,
        symptoms=["Interveinal chlorosis on upper leaves", "Shortened internodes", "Rosette-like appearance in severe cases"],
        causes=["High soil pH", "Sandy soils low in zinc", "Phosphorus excess blocking zinc uptake"],
        treatment=["Apply zinc sulphate foliar spray (0.5–1%)", "Soil application of zinc chelates"],
        prevention=["Maintain soil pH 6.0–6.5", "Apply zinc at planting on known deficient soils"],
        overview="Zinc deficiency shows as white-to-yellow bands between leaf veins, especially on younger leaves.",
        affected_area_hint="Upper leaves",
        scan_status="DISEASE",
        risk_level="LOW",
    ),
    "Magnesium Deficiency": DiseaseInfo(
        name="Magnesium Deficiency",
        type=DiseaseType.NUTRIENT,
        pathogen="Insufficient magnesium in soil",
        severity=SeverityLevel.MILD,
        urgency=Urgency.LOW,
        symptoms=["Interveinal chlorosis on lower leaves", "Marbling pattern on leaves", "Premature senescence"],
        causes=["Sandy acidic soils", "High potassium competing with Mg uptake", "Low organic matter"],
        treatment=["Apply magnesium sulphate (Epsom salt) foliar or soil", "Apply dolomitic lime if pH is low"],
        prevention=["Balanced NPK fertilization", "Maintain soil organic matter"],
        overview="Magnesium deficiency causes interveinal yellowing on lower maize leaves with a distinctive marbled pattern.",
        affected_area_hint="Lower leaves",
        scan_status="DISEASE",
        risk_level="LOW",
    ),
    "Potassium Deficiency": DiseaseInfo(
        name="Potassium Deficiency",
        type=DiseaseType.NUTRIENT,
        pathogen="Insufficient potassium in soil",
        severity=SeverityLevel.MILD,
        urgency=Urgency.MEDIUM,
        symptoms=["Yellowing and firing of leaf margins", "Weak stalks prone to lodging", "Poor grain fill"],
        causes=["Sandy soils with low K", "Heavy rainfall leaching", "Inadequate K fertilizer"],
        treatment=["Apply muriate of potash (MOP) or NPK with adequate K", "Foliar K spray for quick correction"],
        prevention=["Soil test and apply K at planting", "Use crop residue management to retain K"],
        overview="Potassium deficiency appears as yellowing and browning of leaf edges, weakening stalks and reducing yield.",
        affected_area_hint="Leaf margins",
        scan_status="DISEASE",
        risk_level="LOW",
    ),
    "Sulphur Deficiency": DiseaseInfo(
        name="Sulphur Deficiency",
        type=DiseaseType.NUTRIENT,
        pathogen="Insufficient sulphur in soil",
        severity=SeverityLevel.MILD,
        urgency=Urgency.LOW,
        symptoms=["Uniform pale yellow young leaves", "Stunted growth", "Similar to N deficiency but on new leaves"],
        causes=["Low organic matter soils", "Heavy rainfall", "Remote from industrial S deposition"],
        treatment=["Apply ammonium sulphate or elemental sulphur", "Foliar spray of sulphate salts"],
        prevention=["Include sulphur in fertilizer program", "Apply organic amendments"],
        overview="Sulphur deficiency causes pale yellowing of younger leaves, distinct from nitrogen deficiency which affects older leaves first.",
        affected_area_hint="Upper/young leaves",
        scan_status="DISEASE",
        risk_level="LOW",
    ),
    "Multiple Conditions": DiseaseInfo(
        name="Multiple Conditions",
        type=DiseaseType.FUNGAL,
        pathogen="Multiple pathogens / stress factors",
        severity=SeverityLevel.MODERATE,
        urgency=Urgency.HIGH,
        symptoms=["Mixed symptoms on same plant", "Both pest damage and disease lesions", "Overlapping nutrient and pathogen signs"],
        causes=["Combined pest and disease pressure", "Multiple nutrient deficiencies", "Stress compounding infections"],
        treatment=["Identify primary issue through close inspection", "Address most urgent threat first", "Consult extension officer for complex cases"],
        prevention=["Integrated pest management (IPM)", "Regular scouting", "Balanced nutrition and field hygiene"],
        overview="Multiple overlapping conditions detected. Close field inspection is needed to prioritize treatment.",
        affected_area_hint="Varies",
        scan_status="DISEASE",
        risk_level="HIGH",
    ),
}


# East Africa maize calendar (general guidance)
SEASONAL_CALENDAR = [
    {
        "season": "Long Rains Planting",
        "months": "March – April",
        "activities": [
            "Land preparation and early planting",
            "Apply basal fertilizer (DAP) at planting",
            "Monitor for early MSV and armyworm",
        ],
        "risk": "Medium — early pest and viral pressure",
    },
    {
        "season": "Long Rains Growth",
        "months": "May – July",
        "activities": [
            "Top-dress with CAN/urea at knee height",
            "Scout for leaf blights and gray leaf spot",
            "Weed control before canopy closure",
        ],
        "risk": "High — fungal diseases peak in humid weather",
    },
    {
        "season": "Long Rains Harvest",
        "months": "August – September",
        "activities": [
            "Harvest at 18–20% moisture",
            "Dry grain to 13% for storage",
            "Manage crop residue to reduce inoculum",
        ],
        "risk": "Low — focus on storage pests (weevils)",
    },
    {
        "season": "Short Rains Planting",
        "months": "October – November",
        "activities": [
            "Second season planting where rainfall permits",
            "Use shorter-maturity varieties",
            "Armyworm scouting from emergence",
        ],
        "risk": "Medium — armyworm and rust",
    },
    {
        "season": "Short Rains Harvest",
        "months": "December – February",
        "activities": [
            "Harvest before dry spell stress",
            "Plan crop rotation for next season",
            "Soil testing and field mapping",
        ],
        "risk": "Low to medium — drought stress risk",
    },
]

WEATHER_TIPS = [
    {
        "condition": "High humidity (>80%)",
        "tip": "Fungal diseases (NCLB, Gray Leaf Spot) spread rapidly. Scout daily and consider preventive fungicide on susceptible varieties.",
        "icon": "💧",
    },
    {
        "condition": "Warm nights (18–25°C)",
        "tip": "Fall armyworm larvae are most active. Check whorls in the morning for frass and feeding damage.",
        "icon": "🌙",
    },
    {
        "condition": "Heavy rainfall",
        "tip": "Avoid foliar spraying — wait for leaves to dry. Ensure drainage to prevent root stress and secondary infections.",
        "icon": "🌧️",
    },
    {
        "condition": "Dry spell / drought",
        "tip": "Plants under drought stress are more susceptible to pests. Prioritize irrigation for critical growth stages (tasseling/silking).",
        "icon": "☀️",
    },
    {
        "condition": "Cool mornings with dew",
        "tip": "Common rust urediniospores germinate in dew. Inspect lower leaves for early rust pustules.",
        "icon": "🌫️",
    },
    {
        "condition": "Windy conditions",
        "tip": "Rust spores and armyworm moths disperse on wind. Monitor fields downwind of infected areas.",
        "icon": "💨",
    },
]


def get_disease(name: str) -> Optional[DiseaseInfo]:
    """Look up disease by exact or case-insensitive name."""
    if name in MAIZE_DISEASES:
        return MAIZE_DISEASES[name]
    lower = name.lower()
    for key, info in MAIZE_DISEASES.items():
        if key.lower() == lower:
            return info
    return None


def list_disease_names() -> List[str]:
    return list(MAIZE_DISEASES.keys())


def severity_to_api(severity: SeverityLevel) -> str:
    """Map internal severity to Android enum names."""
    mapping = {
        SeverityLevel.NONE: "MILD",
        SeverityLevel.MILD: "MILD",
        SeverityLevel.MODERATE: "MODERATE",
        SeverityLevel.SEVERE: "SEVERE",
    }
    return mapping.get(severity, "MODERATE")


def urgency_to_risk(urgency: Urgency) -> str:
    mapping = {
        Urgency.LOW: "LOW",
        Urgency.MEDIUM: "MEDIUM",
        Urgency.HIGH: "HIGH",
        Urgency.CRITICAL: "HIGH",
    }
    return mapping.get(urgency, "MEDIUM")
