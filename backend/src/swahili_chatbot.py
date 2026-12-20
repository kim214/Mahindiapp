"""
Bilingual maize chatbot — Ollama-first (Phase 3).

Priority: guards → Ollama/Gemini generation (with disease_db reference notes) → refuse.
Dataset Q&A and static template answers are not returned directly.
"""

from __future__ import annotations

import pickle
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

BACKEND_ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_ROOT.parent
SWAHILI_DIR = PROJECT_ROOT / "dataset" / "Swahili"
INDEX_FILE = BACKEND_ROOT / "results" / "chat_index.pkl"

INDEX_VERSION = 2

# Confidence thresholds (Phase 1 — strict)
FAQ_MIN_SCORE = 0.55
CURATED_MIN_SCORE = 0.42
DATASET_MIN_SCORE = 0.35
FAQ_FALLBACK_MIN = 0.58

OFF_TOPIC_CROPS = {
    "coffee", "kahawa", "viazi", "potato", "tomato", "nyanya", "bean", "maharage",
    "cotton", "pamba", "wheat", "ngano", "rice", "mchele", "tea", "chai",
}
MAIZE_TERMS = {
    "maize", "mahindi", "corn", "leaf", "jani", "whorl", "stalk", "shamba",
    "msv", "armyworm", "funza", "blight", "rust", "magonjwa", "mdudu", "kilimo",
    "plant", "crop", "field", "farm", "seed", "mbegu", "mavuno", "fungicide",
}
NON_FARMING_PATTERNS = (
    r"\bweather today\b",
    r"\blike today\b",
    r"\btomorrow forecast\b",
    r"\bwho is\b",
    r"\bfootball\b",
    r"\bbitcoin\b",
)

BAD_ANSWER_PREFIXES = (
    "detailed advisory",
    "english translation",
    "placeholder",
)

SW_TOKENS = {
    "nini", "jinsi", "gani", "mbona", "habari", "asante", "tafadhali", "shida",
    "dalili", "magonjwa", "wadudu", "mahindi", "mkulima", "nifanye", "ninawezaje",
    "maji", "mbegu", "mavuno", "msimu", "mvua", "jani", "mmea", "kilimo", "matibabu",
    "kinga", "funza", "virusi", "kupanda", "kuvuna", "wapi", "wakati",
    "naomba", "saidia", "eleza", "je", "kwa", "kutibu", "kuzuia", "mdudu",
}

MAIZE_CROPS = {"mahindi", "maize", "corn", "zea mays"}

DISEASE_SW: dict[str, str] = {
    "Healthy": "Afya nzuri",
    "Fall Armyworm": "Funza wa Jeshi",
    "Maize Streak Virus": "Virusi vya Mstari wa Mahindi (MSV)",
    "Stalk Borer": "Funza wa Shina",
    "Herbicide Burn": "Uungu wa Dawa ya Magugu",
    "Zinc Deficiency": "Upungufu wa Zinki",
    "Nitrogen Deficiency": "Upungufu wa Nitrojeni",
    "Magnesium Deficiency": "Upungufu wa Magnesiamu",
    "Potassium Deficiency": "Upungufu wa Potasiamu",
    "Sulphur Deficiency": "Upungufu wa Sulfuri",
    "Multiple Conditions": "Hali Nyingi",
    "Northern Corn Leaf Blight": "Ugonjwa wa Majani ya Kaskazini",
    "Common Rust": "Kutu ya Kawaida",
    "Gray Leaf Spot": "Doa la Kijivu kwenye Majani",
    "Corn Earworm": "Funza wa Masoko",
    "Southern Corn Leaf Blight": "Ugonjwa wa Majani ya Kusini",
}

# Aliases for intent routing (normalized substring match)
DISEASE_ALIASES: dict[str, str] = {
    "fall armyworm": "Fall Armyworm",
    "armyworm": "Fall Armyworm",
    "funza wa jeshi": "Fall Armyworm",
    "funza jeshi": "Fall Armyworm",
    "spodoptera": "Fall Armyworm",
    "maize streak": "Maize Streak Virus",
    "msv": "Maize Streak Virus",
    "streak virus": "Maize Streak Virus",
    "mstari wa mahindi": "Maize Streak Virus",
    "virusi vya mstari": "Maize Streak Virus",
    "stalk borer": "Stalk Borer",
    "funza wa shina": "Stalk Borer",
    "stem borer": "Stalk Borer",
    "northern corn leaf blight": "Northern Corn Leaf Blight",
    "nclb": "Northern Corn Leaf Blight",
    "gray leaf spot": "Gray Leaf Spot",
    "grey leaf spot": "Gray Leaf Spot",
    "common rust": "Common Rust",
    "kutu": "Common Rust",
    "nitrogen deficiency": "Nitrogen Deficiency",
    "upungufu wa nitrojeni": "Nitrogen Deficiency",
    "zinc deficiency": "Zinc Deficiency",
    "upungufu wa zinki": "Zinc Deficiency",
    "magnesium deficiency": "Magnesium Deficiency",
    "potassium deficiency": "Potassium Deficiency",
    "sulphur deficiency": "Sulphur Deficiency",
    "sulfur deficiency": "Sulphur Deficiency",
    "herbicide burn": "Herbicide Burn",
    "herbicide damage": "Herbicide Burn",
}


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _detect_language(text: str) -> str:
    words = set(_normalize(text).split())
    sw_score = len(words & SW_TOKENS)
    if re.search(r"\b(ni nini|nifanye nini|inaweza kuwa|habari|asante|tafadhali)\b", text.lower()):
        sw_score += 2
    return "sw" if sw_score >= 2 else "en"


def _is_bad_answer(text: str) -> bool:
    if not text or len(text.strip()) < 50:
        return True
    low = text.strip().lower()
    if any(low.startswith(p) for p in BAD_ANSWER_PREFIXES):
        return True
    # Newsletter / PDF dumps — too long and unstructured
    if len(text) > 1200 and text.count("\n") > 8:
        return True
    return False


def _summarize(text: str, max_len: int = 500) -> str:
    if _is_bad_answer(text):
        return ""
    text = re.sub(r"\s+", " ", text.strip())
    if len(text) <= max_len:
        return text
    cut = text[:max_len]
    last = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
    if last > max_len // 2:
        return cut[: last + 1].strip()
    return cut.strip() + "…"


@dataclass
class QAEntry:
    question_sw: str
    question_en: str
    answer_sw: str
    answer_en: str
    crop: str
    category: str


@dataclass
class CuratedEntry:
    """Verified Q&A from disease_db and app knowledge."""
    questions_en: list[str]
    questions_sw: list[str]
    answer_en: str
    answer_sw: str
    disease: str | None = None
    intent: str = "disease"


def _format_disease_answer_en(info, focus: str = "full") -> str:
    lines = [f"**{info.name}** ({info.type.value.title()})", "", info.overview, ""]
    if focus in ("full", "symptoms"):
        lines += ["**Key symptoms:**", *[f"- {s}" for s in info.symptoms[:5]], ""]
    if focus in ("full", "treatment"):
        lines += ["**Recommended treatment:**", *[f"{i+1}. {t}" for i, t in enumerate(info.treatment[:4])], ""]
    if focus == "full":
        lines += ["**Prevention:**", *[f"- {p}" for p in info.prevention[:3]]]
    return "\n".join(lines).strip()


def _format_disease_answer_sw(info, focus: str = "full") -> str:
    sw_name = DISEASE_SW.get(info.name, info.name)
    lines = [f"**{sw_name}** ({info.type.value})", "", info.overview, ""]
    if focus in ("full", "symptoms"):
        lines += ["**Dalili kuu:**", *[f"- {s}" for s in info.symptoms[:5]], ""]
    if focus in ("full", "treatment"):
        lines += ["**Matibabu yanayopendekezwa:**", *[f"{i+1}. {t}" for i, t in enumerate(info.treatment[:4])], ""]
    if focus == "full":
        lines += ["**Kinga:**", *[f"- {p}" for p in info.prevention[:3]]]
    return "\n".join(lines).strip()


def _build_curated_kb() -> list[CuratedEntry]:
    from disease_db import MAIZE_DISEASES, list_disease_names

    entries: list[CuratedEntry] = []

    for name, info in MAIZE_DISEASES.items():
        sw_name = DISEASE_SW.get(name, name)
        slug = name.lower()
        sw_slug = sw_name.lower()

        entries.append(CuratedEntry(
            questions_en=[
                f"what is {slug}",
                f"tell me about {slug}",
                f"symptoms of {slug}",
                f"treatment for {slug}",
                f"how to treat {slug}",
                f"how to prevent {slug}",
                slug,
            ],
            questions_sw=[
                f"{sw_slug} ni nini",
                f"dalili za {sw_slug}",
                f"matibabu ya {sw_slug}",
                f"ninatibu vipi {sw_slug}",
                sw_slug,
            ],
            answer_en=_format_disease_answer_en(info),
            answer_sw=_format_disease_answer_sw(info),
            disease=name,
            intent="disease",
        ))

    # Symptom-based curated responses
    entries.append(CuratedEntry(
        questions_en=[
            "yellow leaves on maize",
            "leaves turning yellow",
            "chlorosis maize",
            "pale leaves maize",
            "why are my maize leaves yellow",
        ],
        questions_sw=[
            "majani ya mahindi ni manjano",
            "majani yameanza kuwa manjano",
            "kwa nini majani ya mahindi ni ya manjano",
            "majani meupe au manjano mahindi",
        ],
        answer_en=(
            "**Yellow maize leaves** can mean several things:\n\n"
            "1. **Nitrogen deficiency** — yellowing starts on **older/lower** leaves first. "
            "Apply top-dress CAN or urea.\n"
            "2. **Maize Streak Virus (MSV)** — fine **yellow streaks along veins**, spread by leafhoppers. "
            "No cure — remove infected plants and use resistant seed.\n"
            "3. **Zinc deficiency** — yellow/white bands between veins on **younger/upper** leaves.\n"
            "4. **Drought or water stress** — wilting with yellowing.\n\n"
            "For the most accurate diagnosis, upload a clear leaf photo in the **Scan App** tab."
        ),
        answer_sw=(
            "**Majani ya mahindi kuwa manjano** kunaweza kumaanisha:\n\n"
            "1. **Upungufu wa nitrojeni** — manjano huanza kwenye **majani ya chini**. Weka CAN au ureia.\n"
            "2. **Virusi vya Mstari wa Mahindi (MSV)** — **mistari myeupe** kwenye mishipa ya majani. "
            "Hakuna tiba — ondoa mimea yaliyoambukizwa.\n"
            "3. **Upungufu wa zinki** — mistari kwenye majani **mapya/juu**.\n"
            "4. **Ukame au ukosefu wa maji**.\n\n"
            "Pakia picha wazi ya jani kwenye kichupo cha **Changanua** kwa utambuzi sahihi zaidi."
        ),
        intent="symptom_yellow",
    ))

    entries.append(CuratedEntry(
        questions_en=[
            "holes in maize leaves",
            "ragged leaves maize",
            "worm in maize whorl",
            "pest eating maize leaves",
            "frass in whorl",
        ],
        questions_sw=[
            "mashimo kwenye majani ya mahindi",
            "mdudu anakula majani ya mahindi",
            "funza kwenye mahindi",
            "wadudu wananiuma mahindi",
        ],
        answer_en=_format_disease_answer_en(MAIZE_DISEASES["Fall Armyworm"]),
        answer_sw=_format_disease_answer_sw(MAIZE_DISEASES["Fall Armyworm"]),
        disease="Fall Armyworm",
        intent="symptom_holes",
    ))

    entries.append(CuratedEntry(
        questions_en=[
            "yellow streaks on maize leaves",
            "streaks along leaf veins",
            "msv symptoms",
            "maize streak virus symptoms",
        ],
        questions_sw=[
            "mistari myeupe kwenye majani ya mahindi",
            "dalili za virusi vya mstari wa mahindi",
            "msv dalili",
        ],
        answer_en=_format_disease_answer_en(MAIZE_DISEASES["Maize Streak Virus"]),
        answer_sw=_format_disease_answer_sw(MAIZE_DISEASES["Maize Streak Virus"]),
        disease="Maize Streak Virus",
        intent="symptom_streaks",
    ))

    names = list_disease_names()
    disease_list_en = ", ".join(names[:8]) + ("…" if len(names) > 8 else "")
    disease_list_sw = ", ".join(DISEASE_SW.get(n, n) for n in names[:8])

    entries.extend([
        CuratedEntry(
            questions_en=["how do i scan a maize leaf", "how to use scanner", "upload photo maize", "analyze plant"],
            questions_sw=["ninawezaje kuchanganua jani", "jinsi ya kutumia kichanganuzi", "pakia picha mahindi"],
            answer_en=(
                "Open the **Scan App** tab, upload or take a photo of a maize leaf, "
                "then tap **Analyze Plant Health**. You'll get the disease name, confidence score, and treatment advice."
            ),
            answer_sw=(
                "Fungua kichupo cha **Changanua**, pakia au piga picha ya jani la mahindi, "
                "kisha bonyeza **Changanua Afya ya Mmea**. Utapata jina la ugonjwa, kiwango cha uhakika, na ushauri wa matibabu."
            ),
            intent="app_scan",
        ),
        CuratedEntry(
            questions_en=["what diseases can this app detect", "what can you detect", "what conditions"],
            questions_sw=["programu inatambua nini", "magonjwa gani mnaweza kutambua", "hali gani"],
            answer_en=(
                f"This app detects **{len(names)} maize conditions** including: {disease_list_en}. "
                "It uses a MobileNet model trained on real field images."
            ),
            answer_sw=(
                f"Programu hii inatambua **hali {len(names)} za mahindi** ikiwemo: {disease_list_sw}. "
                "Inatumia mfano wa MobileNet uliofunzwa kwa picha halisi za shambani."
            ),
            intent="app_info",
        ),
        CuratedEntry(
            questions_en=["hello", "hi", "help", "start"],
            questions_sw=["habari", "salama", "msaada", "nipo"],
            answer_en=(
                "Hello! I'm **Mahindai**, your maize farming assistant. Ask about maize diseases, pests, nutrients, "
                "planting times, or how to use the scanner — in English or Kiswahili."
            ),
            answer_sw=(
                "Habari! Mimi ni **Mahindai**, msaidizi wako wa kilimo cha mahindi. Uliza kuhusu magonjwa, wadudu, virutubisho, "
                "muda wa kupanda, au jinsi ya kutumia kichanganuzi — kwa Kiingereza au Kiswahili."
            ),
            intent="greeting",
        ),
        CuratedEntry(
            questions_en=["when should i plant maize", "planting season maize", "best time to plant"],
            questions_sw=["ninapande mahindi lini", "msimu wa kupanda mahindi", "wakati bora wa kupanda"],
            answer_en=(
                "In East Africa, plant maize at the start of **long rains (March–April)** or "
                "**short rains (October–November)**. Use certified seed and apply DAP at planting."
            ),
            answer_sw=(
                "Afrika Mashariki, panda mahindi mwanzo wa **mvua kubwa (Machi–Aprili)** au "
                "**mvua fupi (Oktoba–Novemba)**. Tumia mbegu bora na weka DAP wakati wa kupanda."
            ),
            intent="planting",
        ),
    ])

    return entries


class MaizeChatbot:
    """Phase 1: curated-first bilingual chatbot with strict confidence gates."""

    def __init__(self):
        self.entries: list[QAEntry] = []
        self._curated: list[CuratedEntry] = _build_curated_kb()
        self._vectorizer = None
        self._matrix = None
        self._corpus_map: list[tuple[int, str]] = []
        self._rag = None
        self._load_or_build_index()
        self._init_rag()

    def _is_maize_crop(self, crop: str) -> bool:
        c = crop.lower().strip()
        return "mahindi" in c or c in MAIZE_CROPS

    def _load_dataset(self) -> list[QAEntry]:
        try:
            import pandas as pd
        except ImportError:
            return []

        if not SWAHILI_DIR.exists():
            return []

        entries: list[QAEntry] = []
        seen: set[str] = set()

        for fname in ("train.parquet", "dev.parquet", "test.parquet"):
            path = SWAHILI_DIR / fname
            if not path.exists():
                continue
            df = pd.read_parquet(path)
            for _, row in df.iterrows():
                crop = str(row.get("crop", "") or "")
                if not self._is_maize_crop(crop):
                    continue

                q_en = str(row.get("question_en", "") or "").strip()
                q_sw = str(row.get("question_sw", "") or "").strip()
                a_en = str(row.get("answer_en", "") or "").strip()
                a_sw = str(row.get("answer_sw", "") or "").strip()

                if len(q_en) < 8 and len(q_sw) < 8:
                    continue
                if _is_bad_answer(a_sw) and _is_bad_answer(a_en):
                    continue

                key = (q_en[:80], q_sw[:80])
                if key in seen:
                    continue
                seen.add(key)

                entries.append(QAEntry(
                    question_sw=q_sw,
                    question_en=q_en,
                    answer_sw=a_sw,
                    answer_en=a_en,
                    crop=crop,
                    category=str(row.get("category", "") or ""),
                ))
        return entries

    def _load_or_build_index(self) -> None:
        if INDEX_FILE.exists():
            try:
                with open(INDEX_FILE, "rb") as f:
                    data = pickle.load(f)
                if data.get("version") == INDEX_VERSION:
                    self.entries = data["entries"]
                    self._vectorizer = data["vectorizer"]
                    self._matrix = data["matrix"]
                    self._corpus_map = data.get("corpus_map", [])
                    return
            except Exception:
                pass
        self._build_index()

    def _build_index(self) -> None:
        from sklearn.feature_extraction.text import TfidfVectorizer

        self.entries = self._load_dataset()
        if not self.entries:
            self._vectorizer = None
            self._matrix = None
            return

        corpus = []
        self._corpus_map = []
        for i, e in enumerate(self.entries):
            if e.question_en:
                corpus.append(_normalize(e.question_en))
                self._corpus_map.append((i, "en"))
            if e.question_sw:
                corpus.append(_normalize(e.question_sw))
                self._corpus_map.append((i, "sw"))

        if not corpus:
            return

        self._vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=15000,
            sublinear_tf=True,
            min_df=1,
        )
        self._matrix = self._vectorizer.fit_transform(corpus)

        INDEX_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(INDEX_FILE, "wb") as f:
            pickle.dump(
                {
                    "version": INDEX_VERSION,
                    "entries": self.entries,
                    "vectorizer": self._vectorizer,
                    "matrix": self._matrix,
                    "corpus_map": self._corpus_map,
                },
                f,
            )

    def _rag_chunk_builder(self):
        return (
            self._curated,
            self.entries,
            _format_disease_answer_en,
            _format_disease_answer_sw,
            _is_bad_answer,
            _summarize,
            DISEASE_SW,
        )

    def _init_rag(self) -> None:
        try:
            from rag_engine import get_rag_engine
            self._rag = get_rag_engine(self._rag_chunk_builder)
        except Exception:
            self._rag = None

    def _fuzzy_score(self, query: str, target: str) -> float:
        if not target:
            return 0.0
        try:
            from rapidfuzz import fuzz
            return fuzz.token_set_ratio(query, target) / 100.0
        except ImportError:
            from difflib import SequenceMatcher
            return SequenceMatcher(None, query, target).ratio()

    def _route_intent(self, query: str, raw_message: str) -> tuple[str | None, str | None]:
        """Return (disease_name, intent_tag) from keywords and aliases."""
        q = query
        raw_low = raw_message.lower()

        # App / scan intents
        if re.search(r"\b(scan|scanner|upload|photo|picture|changanua|picha|kamera)\b", q):
            return None, "app_scan"

        # Symptom intents
        if re.search(r"\b(yellow|manjano|chlorosis|pale|eupe)\b", q):
            if re.search(r"\b(streak|mistari|msv|vein)\b", q):
                return "Maize Streak Virus", "symptom_streaks"
            return None, "symptom_yellow"

        if re.search(r"\b(hole|holes|mashimo|ragged|frass|whorl|funza|worm|mdudu)\b", q):
            return "Fall Armyworm", "symptom_holes"

        if re.search(r"\b(streak|mistari|msv)\b", q):
            return "Maize Streak Virus", "symptom_streaks"

        # Disease alias match
        for alias, disease in sorted(DISEASE_ALIASES.items(), key=lambda x: -len(x[0])):
            if alias in q or alias in raw_low:
                return disease, "disease"

        return None, None

    def _is_off_topic(self, query: str) -> bool:
        words = set(query.split())
        if words & OFF_TOPIC_CROPS and not (words & MAIZE_TERMS):
            return True
        for pat in NON_FARMING_PATTERNS:
            if re.search(pat, query) and not (words & MAIZE_TERMS):
                return True
        return False

    def _match_curated(self, query: str, lang: str, intent: str | None = None) -> tuple[str, float, str] | None:
        best_score = 0.0
        best_answer = ""
        best_source = "curated"

        for entry in self._curated:
            targets = entry.questions_en + entry.questions_sw
            for tgt in targets:
                score = self._fuzzy_score(query, _normalize(tgt))
                if intent and entry.intent == intent:
                    score += 0.15
                if score > best_score:
                    best_score = score
                    best_answer = entry.answer_sw if lang == "sw" else entry.answer_en
                    best_source = f"curated:{entry.intent}"

        if best_score >= (CURATED_MIN_SCORE if intent else FAQ_MIN_SCORE):
            return best_answer, best_score, best_source
        return None

    def _match_disease_direct(self, disease_name: str, lang: str) -> tuple[str, float, str] | None:
        from disease_db import get_disease

        info = get_disease(disease_name)
        if not info:
            return None
        answer = _format_disease_answer_sw(info) if lang == "sw" else _format_disease_answer_en(info)
        return answer, 0.92, f"disease_db:{disease_name}"

    def _match_dataset(self, query: str, lang: str) -> tuple[str, float] | None:
        if self._vectorizer is None or self._matrix is None or not self.entries:
            return None

        q_vec = self._vectorizer.transform([query])
        scores = (self._matrix * q_vec.T).toarray().flatten()
        top_idx = np.argsort(scores)[::-1][:6]

        best_score = 0.0
        best_answer = ""

        for idx in top_idx:
            tfidf = float(scores[idx])
            if tfidf < 0.05 or idx >= len(self._corpus_map):
                continue

            entry_i, field = self._corpus_map[idx]
            e = self.entries[entry_i]

            q_text = _normalize(e.question_en if field == "en" else e.question_sw)
            fuzzy = self._fuzzy_score(query, q_text)
            combined = 0.4 * tfidf + 0.6 * fuzzy

            if combined <= best_score:
                continue

            raw = e.answer_sw if lang == "sw" else e.answer_en
            if lang == "sw" and _is_bad_answer(raw):
                raw = e.answer_en
            summary = _summarize(raw)
            if not summary:
                continue

            best_score = combined
            best_answer = summary

        if best_score >= DATASET_MIN_SCORE and best_answer:
            return best_answer, best_score
        return None

    def _unsure_response(self, lang: str) -> str:
        if lang == "sw":
            return (
                "Samahani, sina uhakika wa kutosha kujibu swali hilo kwa usahihi. "
                "Jaribu kuuliza kuhusu ugonjwa maalum (mf. Funza wa Jeshi, MSV), dalili (majani manjano), "
                "au pakia picha kwenye kichupo cha **Changanua** kwa utambuzi sahihi zaidi."
            )
        return (
            "I'm not confident enough to answer that accurately. "
            "Try asking about a specific condition (e.g. Fall Armyworm, MSV), a symptom (yellow leaves), "
            "or upload a photo in the **Scan App** tab for a more precise diagnosis."
        )

    def _ollama_unavailable_response(self, lang: str) -> str:
        if lang == "sw":
            return (
                "Samahani, huduma ya AI haipatikani kwa sasa. "
                "Seva ya Ollama kwenye Google Cloud haipatikani — jaribu tena baada ya dakika chache."
            )
        return (
            "Sorry, the AI service is unavailable right now. "
            "The cloud Ollama server could not be reached — please try again in a few minutes."
        )

    def _offline_answer(
        self,
        query: str,
        lang: str,
        disease_hint: str | None,
        intent: str | None,
        from_scan: bool = False,
    ) -> tuple[str, float, str] | None:
        """Answer from the built-in knowledge base when no LLM server is reachable."""
        hit = None
        try:
            if from_scan and disease_hint:
                hit = self._match_disease_direct(disease_hint, lang)
            if hit is None:
                hit = self._match_curated(query, lang, intent)
            if hit is None and disease_hint:
                hit = self._match_disease_direct(disease_hint, lang)
            if hit is None:
                ds = self._match_dataset(query, lang)
                if ds:
                    hit = (ds[0], ds[1], "dataset")
        except Exception:
            hit = None
        if hit is None:
            return None
        answer, score, source = hit
        note = (
            "\n\n_(Jibu kutoka hifadhidata ya ndani — huduma ya AI haipatikani kwa sasa.)_"
            if lang == "sw"
            else "\n\n_(Answer from the built-in knowledge base — the AI service is offline right now.)_"
        )
        return answer + note, float(min(score, 1.0)), f"offline:{source}"

    def chat_stream(self, message: str, lang: str = "en", scan_context: dict | None = None):
        """Yield assistant reply text in chunks for streaming UI."""
        if not message or not message.strip():
            return

        detected = _detect_language(message)
        reply_lang = lang if lang in ("en", "sw") else detected
        query = _normalize(message)

        if self._is_off_topic(query):
            yield self._unsure_response(reply_lang)
            return

        disease_hint, intent = self._route_intent(query, message)

        from scan_context import is_scan_related_query, ScanContext

        from_scan = False
        if scan_context and is_scan_related_query(query, message):
            ctx = ScanContext.from_dict(scan_context)
            if ctx:
                disease_hint = ctx.disease_name
                from_scan = True

        if self._rag is not None:
            try:
                for token in self._rag.answer_stream(
                    message,
                    reply_lang,
                    scan_context=scan_context,
                    disease_hint=disease_hint,
                ):
                    if token:
                        yield token
                return
            except Exception:
                pass

        offline = self._offline_answer(query, reply_lang, disease_hint, intent, from_scan)
        yield offline[0] if offline else self._ollama_unavailable_response(reply_lang)

    def chat(self, message: str, lang: str = "en", scan_context: dict | None = None) -> dict:
        if not message or not message.strip():
            empty = {
                "en": "Please type a question about maize farming or this app.",
                "sw": "Tafadhali andika swali kuhusu kilimo cha mahindi au programu hii.",
            }
            return {
                "response": empty.get(lang, empty["en"]),
                "detected_language": lang,
                "response_language": lang,
                "confidence": 0.0,
                "source": "empty",
            }

        detected = _detect_language(message)
        reply_lang = lang if lang in ("en", "sw") else detected
        query = _normalize(message)

        if self._is_off_topic(query):
            return {
                "response": self._unsure_response(reply_lang),
                "detected_language": detected,
                "response_language": reply_lang,
                "confidence": 0.0,
                "source": "off_topic",
            }

        disease_hint, intent = self._route_intent(query, message)

        from scan_context import is_scan_related_query, ScanContext

        from_scan = False
        if scan_context and is_scan_related_query(query, message):
            ctx = ScanContext.from_dict(scan_context)
            if ctx:
                disease_hint = ctx.disease_name
                from_scan = True

        # Primary path — Ollama / Gemini writes every on-topic answer
        if self._rag is not None:
            try:
                rag_hit = self._rag.answer(
                    message,
                    reply_lang,
                    scan_context=scan_context,
                    disease_hint=disease_hint,
                )
                if rag_hit:
                    return {
                        "response": rag_hit["response"],
                        "detected_language": detected,
                        "response_language": reply_lang,
                        "confidence": rag_hit["confidence"],
                        "source": rag_hit["source"],
                        "llm_provider": rag_hit.get("llm_provider"),
                    }
            except Exception:
                pass

        # LLM unreachable — answer from the built-in knowledge base instead of failing
        offline = self._offline_answer(query, reply_lang, disease_hint, intent, from_scan)
        if offline:
            return {
                "response": offline[0],
                "detected_language": detected,
                "response_language": reply_lang,
                "confidence": offline[1],
                "source": offline[2],
            }

        return {
            "response": self._ollama_unavailable_response(reply_lang),
            "detected_language": detected,
            "response_language": reply_lang,
            "confidence": 0.0,
            "source": "ollama_offline",
        }


_bot: MaizeChatbot | None = None


def get_chatbot() -> MaizeChatbot:
    global _bot
    if _bot is None:
        _bot = MaizeChatbot()
    return _bot
