"""
Phase 3 — Last scan context for personalized chat answers.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any

SCAN_QUERY_PATTERNS = (
    r"\b(my scan|last scan|scan result|recent scan|from (the )?scan|after scan)\b",
    r"\b(what should i do|what do i do|next step|treatment plan|recommend)\b",
    r"\b(what did (you|it) (find|detect|show)|based on (my|the) (photo|image|scan))\b",
    r"\b(this (disease|condition|result|diagnosis)|that result)\b",
    r"\b(matokeo|uchanganuzi|picha yangu|nifanye nini|matibabu gani|hii hali|ugonjwa huu)\b",
    r"\b(explain (my|the) (result|diagnosis)|tell me about my)\b",
)

FOLLOW_UP_PATTERNS = (
    r"\b(how (do i|to) treat|what (is|are) the) (symptom|treatment|prevention)\b",
    r"\b(is it serious|how urgent|should i worry)\b",
    r"\b(ninatibu vipi|dalili|ukali|hatari)\b",
)


@dataclass
class ScanContext:
    disease_name: str
    confidence: float
    severity: str = ""
    disease_type: str = ""
    overview: str = ""
    ai_advice: str = ""
    treatment: list[str] = field(default_factory=list)
    prevention: list[str] = field(default_factory=list)
    symptoms: list[str] = field(default_factory=list)
    scanned_at: str = ""

    @classmethod
    def from_prediction(cls, pred: dict[str, Any]) -> ScanContext:
        return cls(
            disease_name=str(pred.get("disease_name", "") or ""),
            confidence=float(pred.get("confidence", 0) or 0),
            severity=str(pred.get("severity", "") or ""),
            disease_type=str(pred.get("disease_type", "") or ""),
            overview=str(pred.get("overview", "") or ""),
            ai_advice=str(pred.get("ai_advice", "") or ""),
            treatment=list(pred.get("treatment") or []),
            prevention=list(pred.get("prevention") or []),
            symptoms=list(pred.get("symptoms") or [])[:5],
            scanned_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> ScanContext | None:
        if not data or not data.get("disease_name"):
            return None
        return cls(
            disease_name=str(data.get("disease_name", "")),
            confidence=float(data.get("confidence", 0) or 0),
            severity=str(data.get("severity", "")),
            disease_type=str(data.get("disease_type", "")),
            overview=str(data.get("overview", "")),
            ai_advice=str(data.get("ai_advice", "")),
            treatment=list(data.get("treatment") or []),
            prevention=list(data.get("prevention") or []),
            symptoms=list(data.get("symptoms") or [])[:5],
            scanned_at=str(data.get("scanned_at", "")),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def display_name(self, lang: str) -> str:
        if lang == "sw":
            from swahili_chatbot import DISEASE_SW
            return DISEASE_SW.get(self.disease_name, self.disease_name)
        return self.disease_name

    def format_prompt_block(self, lang: str) -> str:
        name = self.display_name(lang)
        pct = int(self.confidence * 100)
        lines = [
            f"RECENT LEAF SCAN (use this when the farmer refers to their scan or photo):",
            f"- Condition: {name} ({self.disease_name})",
            f"- Confidence: {pct}%",
        ]
        if self.severity:
            lines.append(f"- Severity: {self.severity}")
        if self.disease_type:
            lines.append(f"- Type: {self.disease_type}")
        if self.overview:
            lines.append(f"- Overview: {self.overview[:400]}")
        if self.ai_advice:
            lines.append(f"- AI field advice: {self.ai_advice[:400]}")
        if self.treatment:
            lines.append("- Treatment steps: " + "; ".join(self.treatment[:4]))
        if self.symptoms:
            lines.append("- Key symptoms: " + "; ".join(self.symptoms[:4]))
        return "\n".join(lines)


def is_scan_related_query(query: str, raw_message: str) -> bool:
    text = f"{query} {raw_message.lower()}"
    for pat in SCAN_QUERY_PATTERNS + FOLLOW_UP_PATTERNS:
        if re.search(pat, text, re.I):
            return True
    return False


def query_mentions_scan_disease(query: str, raw_message: str, disease_name: str) -> bool:
    if not disease_name:
        return False
    low = f"{query} {raw_message.lower()}"
    slug = disease_name.lower()
    if slug in low:
        return True
    from swahili_chatbot import DISEASE_SW
    sw = DISEASE_SW.get(disease_name, "").lower()
    if sw and sw in low:
        return True
    # Partial alias only when farmer refers to their own result
    if not re.search(r"\b(my|this|that|scan|matokeo|hii|huu|uchanganuzi|photo|picha)\b", low):
        return False
    for alias in (slug.split()[0], "armyworm", "funza", "msv", "blight", "rust"):
        if len(alias) > 3 and alias in low and alias in slug:
            return True
    return False


def format_scan_aware_reply(ctx: ScanContext, lang: str, include_full_disease: bool = True) -> str:
    """Build a personalized answer anchored to the last scan."""
    from disease_db import get_disease

    name = ctx.display_name(lang)
    pct = int(ctx.confidence * 100)

    if lang == "sw":
        intro = (
            f"**Kulingana na uchanganuzi wako wa hivi karibuni**, mfano wetu ulitambua "
            f"**{name}** kwa uhakika wa **{pct}%**."
        )
        if ctx.severity:
            intro += f" Ukali: **{ctx.severity}**."
    else:
        intro = (
            f"**Based on your recent scan**, our model detected **{name}** "
            f"with **{pct}%** confidence."
        )
        if ctx.severity:
            intro += f" Severity: **{ctx.severity}**."

    parts = [intro, ""]

    if ctx.ai_advice:
        label = "**Ushauri wa shambani:**" if lang == "sw" else "**Field advice:**"
        parts += [label, ctx.ai_advice, ""]

    if ctx.treatment:
        label = "**Hatua za matibabu (kutoka uchanganuzi):**" if lang == "sw" else "**Treatment steps (from your scan):**"
        parts += [label] + [f"{i+1}. {t}" for i, t in enumerate(ctx.treatment[:5])] + [""]

    if include_full_disease:
        info = get_disease(ctx.disease_name)
        if info:
            if lang == "sw":
                from swahili_chatbot import _format_disease_answer_sw
                parts.append(_format_disease_answer_sw(info, focus="full"))
            else:
                from swahili_chatbot import _format_disease_answer_en
                parts.append(_format_disease_answer_en(info, focus="full"))

    follow = (
        "Uliza maswali zaidi kuhusu dalili, kinga, au hatua inayofuata — nina kumbukumbu ya uchanganuzi wako."
        if lang == "sw"
        else "Ask follow-up questions about symptoms, prevention, or next steps — I remember your scan context."
    )
    parts.append(follow)
    return "\n".join(parts).strip()
