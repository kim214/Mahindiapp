"""
Maize Health AI — premium Gradio web interface with real field imagery.
Run from backend/:  python app/app.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = BACKEND_ROOT / "src"
ASSETS_DIR = BACKEND_ROOT / "assets" / "reference"
UI_DIR = BACKEND_ROOT / "assets" / "ui"
CSS_FILE = Path(__file__).resolve().parent / "ui.css"
sys.path.insert(0, str(SRC_DIR))

from env_loader import load_env  # noqa: E402

load_env(BACKEND_ROOT)

import gradio as gr

from disease_db import (  # noqa: E402
    DiseaseType,
    get_disease,
    list_disease_names,
)
from predict import get_predictor  # noqa: E402
from plant_validator import PlantValidationError  # noqa: E402
from swahili_chatbot import DISEASE_SW, get_chatbot  # noqa: E402
from translations import LANG_EN, LANG_SW, seasonal_calendar, tab_labels, t, weather_tips  # noqa: E402

CUSTOM_CSS = CSS_FILE.read_text(encoding="utf-8") if CSS_FILE.exists() else ""

# Force light UI even when the visitor's browser/OS prefers dark mode.
FORCE_LIGHT_HEAD = """
<script>
(function () {
  function forceLight() {
    document.documentElement.classList.remove("dark");
    document.documentElement.style.colorScheme = "light";
    document.querySelectorAll(".dark").forEach(function (el) {
      el.classList.remove("dark");
    });
  }
  forceLight();
  document.addEventListener("DOMContentLoaded", forceLight);
  window.addEventListener("load", forceLight);
  new MutationObserver(forceLight).observe(document.documentElement, {
    attributes: true,
    attributeFilter: ["class"],
    subtree: true,
  });
})();
</script>
"""

SEVERITY_COLORS = {
    "None": "#43A047", "Mild": "#8BC34A",
    "Moderate": "#F9A825", "Severe": "#E53935",
}

TYPE_BADGE_COLORS = {
    DiseaseType.HEALTH: ("#E8F5E9", "#1B5E20"),
    DiseaseType.FUNGAL: ("#FFF3E0", "#E65100"),
    DiseaseType.VIRAL: ("#F3E5F5", "#6A1B9A"),
    DiseaseType.BACTERIAL: ("#E3F2FD", "#1565C0"),
    DiseaseType.PEST: ("#FFEBEE", "#C62828"),
    DiseaseType.NUTRIENT: ("#FFF8E1", "#F57F17"),
}


def _file_url(path: Path) -> str:
    """Absolute path URL for Gradio 6 HTML/static file serving."""
    return f"/file={path.resolve().as_posix()}"


def _img_data_uri(path: Path, max_bytes: int = 400_000) -> str | None:
    """Embed small images as base64 for reliable display inside gr.HTML."""
    import base64
    import mimetypes

    if not path.exists() or path.stat().st_size > max_bytes:
        return None
    mime = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def _img_src(path: Path) -> str:
    """Prefer data URI for HTML blocks; fall back to /file= URL."""
    return _img_data_uri(path) or _file_url(path)


def _first_image(folder: Path) -> Path | None:
    exts = ("*.jpg", "*.jpeg", "*.png", "*.webp")
    for ext in exts:
        imgs = sorted(folder.glob(ext))
        if imgs:
            return imgs[0]
    return None


def load_example_images() -> list[str]:
    examples = []
    if not ASSETS_DIR.exists():
        return examples
    for class_dir in sorted(ASSETS_DIR.iterdir()):
        try:
            if not class_dir.is_dir():
                continue
        except OSError:
            continue
        img = _first_image(class_dir)
        if img:
            examples.append(str(img))
    return examples


def build_navbar_html(predictor, lang: str = LANG_EN) -> str:
    badge = t("badge_demo", lang) if predictor.demo_mode else t("badge_ai", lang)
    return f"""
    <nav class="mh-nav">
        <div class="mh-logo">
            <div class="mh-logo-icon">🌽</div>
            {t("app_name", lang)}
        </div>
        <span class="mh-nav-badge">{badge}</span>
    </nav>
    """


def build_phone_mockup_html(lang: str = LANG_EN) -> str:
    scan_img = UI_DIR / "hero_scan.jpg"
    if not scan_img.exists():
        scan_img = UI_DIR / "hero_field.jpg"
    img_tag = ""
    if scan_img.exists():
        img_tag = f'<img src="{_img_src(scan_img)}" alt="Scan preview"/>'
    return f"""
    <div class="mh-phone-wrap float-anim">
        <div class="mh-phone pulse-anim">
            <div class="mh-phone-notch"></div>
            <div class="mh-phone-screen">
                {img_tag}
                <div class="mh-phone-ui">
                    <div style="font-size:0.7rem;font-weight:700;color:#1B5E20 !important;">{t("phone_scanner", lang)}</div>
                    <div class="scan-line"></div>
                    <div class="mh-phone-result">
                        <strong>{t("phone_detected", lang)}</strong>
                        <span>{t("phone_confidence", lang)}</span>
                    </div>
                </div>
            </div>
        </div>
    </div>
    """


def build_landing_page_html(predictor, num_classes: int, lang: str = LANG_EN) -> str:
    hero_bg = UI_DIR / "hero_field.jpg"
    bg_style = f"background-image:url('{_img_src(hero_bg)}');" if hero_bg.exists() else ""
    if predictor.demo_mode:
        model_note = t("step2_desc_en", lang)
    else:
        model_note = t("step2_desc_model", lang, n=len(predictor.class_names))

    return f"""
    <section class="mh-landing-hero">
        <div class="mh-landing-bg" style="{bg_style}"></div>
        <div class="mh-landing-overlay"></div>
        <div class="mh-landing-inner">
            <div class="mh-landing-text">
                <h1 class="anim-1">{t("hero_title_1", lang)} <span>{t("hero_title_2", lang)}</span></h1>
                <p class="anim-2">{t("hero_tagline", lang)}</p>
                <div class="mh-cta-row anim-3">
                    <span class="mh-cta-primary">{t("cta_scan", lang)}</span>
                    <span class="mh-cta-secondary">{t("cta_free", lang)}</span>
                </div>
                <div class="mh-hero-metrics anim-4">
                    <div class="mh-metric"><div class="mh-metric-val">{num_classes}+</div><div class="mh-metric-lbl">{t("metric_conditions", lang)}</div></div>
                    <div class="mh-metric"><div class="mh-metric-val">&lt;5s</div><div class="mh-metric-lbl">{t("metric_scan_time", lang)}</div></div>
                    <div class="mh-metric"><div class="mh-metric-val">1.7K</div><div class="mh-metric-lbl">{t("metric_training", lang)}</div></div>
                    <div class="mh-metric"><div class="mh-metric-val">📱</div><div class="mh-metric-lbl">{t("metric_android", lang)}</div></div>
                </div>
            </div>
            {build_phone_mockup_html(lang)}
        </div>
    </section>

    <section class="mh-section">
        <h2 class="mh-section-title anim-1">{t("how_title", lang)}</h2>
        <p class="mh-section-sub anim-2">{t("how_sub", lang)}</p>
        <div class="mh-steps">
            <div class="mh-step anim-3">
                <div class="mh-step-num">1</div>
                <h4>{t("step1_title", lang)}</h4>
                <p>{t("step1_desc", lang)}</p>
            </div>
            <div class="mh-step anim-4">
                <div class="mh-step-num">2</div>
                <h4>{t("step2_title", lang)}</h4>
                <p>{model_note}</p>
            </div>
            <div class="mh-step anim-5">
                <div class="mh-step-num">3</div>
                <h4>{t("step3_title", lang)}</h4>
                <p>{t("step3_desc", lang)}</p>
            </div>
        </div>
    </section>

    <section class="mh-section">
        <h2 class="mh-section-title">{t("features_title", lang)}</h2>
        <p class="mh-section-sub">{t("features_sub", lang)}</p>
        {build_features_html(lang)}
    </section>

    <div class="mh-trust">
        <div class="mh-trust-item"><strong>11</strong><span>{t("trust_classes", lang)}</span></div>
        <div class="mh-trust-item"><strong>64%</strong><span>{t("trust_accuracy", lang)}</span></div>
        <div class="mh-trust-item"><strong>100%</strong><span>{t("trust_photos", lang)}</span></div>
        <div class="mh-trust-item"><strong>24/7</strong><span>{t("trust_instant", lang)}</span></div>
    </div>
    """


def build_hero_html(predictor, num_classes: int, lang: str = LANG_EN) -> str:
    """Legacy wrapper — navbar + landing."""
    return build_navbar_html(predictor, lang) + build_landing_page_html(predictor, num_classes, lang)


def build_features_html(lang: str = LANG_EN) -> str:
    features = [
        ("feature_1.jpg", t("feat_scan", lang), t("feat_scan_desc", lang)),
        ("feature_2.jpg", t("feat_treat", lang), t("feat_treat_desc", lang)),
        ("feature_3.jpg", t("feat_cal", lang), t("feat_cal_desc", lang)),
        ("feature_4.jpg", t("feat_data", lang), t("feat_data_desc", lang)),
    ]
    cards = []
    for fname, title, desc in features:
        img_path = UI_DIR / fname
        img_tag = ""
        if img_path.exists():
            img_tag = f'<img src="{_img_src(img_path)}" alt="{title}"/>'
        else:
            img_tag = f'<div style="height:120px;background:linear-gradient(135deg,#2E7D32,#43A047);"></div>'
        cards.append(f"""
        <div class="mh-feature">
            {img_tag}
            <div class="mh-feature-body">
                <h4>{title}</h4>
                <p>{desc}</p>
            </div>
        </div>""")
    return f'<div class="mh-features">{"".join(cards)}</div>'


def load_gallery_items() -> list[tuple[str, str]]:
    """Return (image_path, caption) pairs for gr.Gallery."""
    items: list[tuple[str, str]] = []
    if not ASSETS_DIR.exists():
        return items
    for class_dir in sorted(ASSETS_DIR.iterdir()):
        if not class_dir.is_dir():
            continue
        img = _first_image(class_dir)
        if img:
            info = get_disease(class_dir.name)
            dtype = info.type.value.title() if info else "Unknown"
            items.append((str(img.resolve()), f"{class_dir.name} ({dtype})"))
    return items


def load_gallery_html(lang: str = LANG_EN) -> str:
    """Fallback HTML gallery with embedded images."""
    if not ASSETS_DIR.exists():
        return "<p style='color:#333;'>No reference images found.</p>"
    items = []
    sev_lbl = t("gallery_severity", lang)
    for class_dir in sorted(ASSETS_DIR.iterdir()):
        if not class_dir.is_dir():
            continue
        img = _first_image(class_dir)
        if not img:
            continue
        src = _img_src(img)
        info = get_disease(class_dir.name)
        dtype = info.type.value if info else "unknown"
        bg, fg = TYPE_BADGE_COLORS.get(info.type if info else DiseaseType.HEALTH, ("#EEE", "#333"))
        sev = info.severity.value if info else "—"
        disp = DISEASE_SW.get(class_dir.name, class_dir.name) if lang == LANG_SW else class_dir.name
        items.append(f"""
        <div class="mh-gallery-card">
            <img src="{src}" alt="{disp}"/>
            <div class="mh-gallery-info">
                <span class="mh-type-badge" style="background:{bg};color:{fg}">{dtype}</span>
                <h4>{disp}</h4>
                <p style="margin:0.35rem 0 0;font-size:0.85rem;color:#444;">{sev_lbl}: {sev}</p>
            </div>
        </div>""")
    return f'<div class="mh-gallery">{"".join(items)}</div>'


def severity_html(severity: str, confidence: float, disease: str, dtype: str = "", lang: str = LANG_EN) -> str:
    from swahili_chatbot import DISEASE_SW as _DS
    color = SEVERITY_COLORS.get(severity, "#F9A825")
    pct = int(confidence * 100)
    type_bg, type_fg = TYPE_BADGE_COLORS.get(
        next((t for t in DiseaseType if t.value == dtype.lower()), DiseaseType.HEALTH),
        ("#EEE", "#333"),
    ) if dtype else ("#E8F5E9", "#1B5E20")
    disp_name = _DS.get(disease, disease) if lang == LANG_SW else disease
    sev_lbl = t("severity", lang)
    conf_lbl = t("confidence", lang)

    return f"""
    <div class="mh-result">
        <p class="mh-result-label">{t("result_label", lang)}</p>
        <p class="mh-result-disease">{disp_name}</p>
        <div class="mh-result-meta">
            <span class="mh-pill" style="background:{color}22;color:{color};">{severity} {sev_lbl}</span>
            <span class="mh-pill" style="background:{type_bg};color:{type_fg};">{dtype.title() if dtype else 'Unknown'}</span>
            <span class="mh-pill" style="background:#E8F5E9;color:#1B5E20;">{pct}% {conf_lbl}</span>
        </div>
        <div class="mh-confidence-bar">
            <div class="mh-confidence-fill" style="background:{color};width:{min(pct,100)}%;"></div>
        </div>
    </div>
    """


def diagnose(image, lang: str = LANG_EN):
    if image is None:
        return (
            t("scan_upload_prompt", lang),
            "",
            f"""<div class="mh-result"><p class="mh-result-label">{t("scan_awaiting", lang)}</p>
            <p style="color:#666;margin:0;">{t("scan_awaiting_hint", lang)}</p></div>""",
            None,
            None,
        )

    predictor = get_predictor()
    try:
        result = predictor.predict(image)
    except PlantValidationError as exc:
        msg = exc.message_sw if lang == LANG_SW else exc.message_en
        rejection = f"""<div class="mh-result" style="border-left:4px solid #E53935;background:#FFF5F5;">
            <p class="mh-result-label" style="color:#C62828;">{t("scan_rejected_title", lang)}</p>
            <p style="color:#444;margin:0.5rem 0 0;line-height:1.6;">{msg}</p>
            <p style="color:#666;margin:0.75rem 0 0;font-size:0.9rem;">{t("scan_rejected_hint", lang)}</p>
        </div>"""
        return (
            t("scan_rejected_title", lang),
            "",
            rejection,
            None,
            None,
        )

    info = get_disease(result["disease_name"])

    gauge = severity_html(
        info.severity.value if info else "Moderate",
        result["confidence"],
        result["disease_name"],
        result.get("disease_type", ""),
        lang,
    )

    model_label = result.get("model_type", "demo")
    if lang == LANG_SW:
        mode = (
            "Uchanganuzi mahiri (kulinganisha picha + uchambuzi wa muonekano)"
            if result["demo_mode"]
            else "MobileNet — imefunzwa kwa dataset yako ya madarasa 11"
        )
    elif result["demo_mode"]:
        mode = "Smart Analysis (reference matching + heuristics)"
    elif model_label == "mobilenet_keras":
        mode = "MobileNet — trained on your 11-class field dataset"
    else:
        mode = "Trained AI model"

    disp_name = DISEASE_SW.get(result["disease_name"], result["disease_name"]) if lang == LANG_SW else result["disease_name"]

    ref_img = ""
    ref_dir = ASSETS_DIR / result["disease_name"]
    if ref_dir.exists():
        ref = _first_image(ref_dir)
        if ref:
            ref_img = f'\n<img src="{_img_src(ref)}" style="width:100%;max-height:200px;object-fit:cover;border-radius:12px;margin:0.75rem 0;" alt="Reference"/>'

    diagnosis = f"""## {disp_name}
{ref_img}

| | |
|---|---|
| **{t("confidence", lang).title()}** | {result['confidence']*100:.1f}% |
| **Type** | {result.get('disease_type', 'unknown').title()} |
| **Pathogen** | {result.get('pathogen', 'N/A')} |
| **Urgency** | {result.get('urgency', 'Medium')} |
| **Engine** | {mode} |

### {t("overview", lang)}
{result['overview']}

### {t("ai_advice", lang)}
{result['ai_advice']}
"""

    treatment = f"""### {t("treatment", lang)}
{chr(10).join(f'**{i+1}.** {tr}' for i, tr in enumerate(result['treatment']))}

---

### {t("prevention", lang)}
{chr(10).join(f'- {p}' for p in result['prevention'])}

### {t("symptoms", lang)}
{chr(10).join(f'- {s}' for s in result.get('symptoms', [])[:5])}
"""

    probs = result.get("probabilities", {})
    chart_data = {k: v for k, v in sorted(probs.items(), key=lambda x: -x[1])[:6]}

    from scan_context import ScanContext

    scan_ctx = ScanContext.from_prediction(result).to_dict()
    return diagnosis, treatment, gauge, chart_data, scan_ctx


def encyclopedia_entry(name: str, lang: str = LANG_EN) -> str:
    info = get_disease(name)
    if not info:
        return t("enc_not_found", lang)

    disp = DISEASE_SW.get(name, name) if lang == LANG_SW else info.name

    ref_html = ""
    ref_dir = ASSETS_DIR / name
    if ref_dir.exists():
        img = _first_image(ref_dir)
        if img:
            ref_html = f'<img src="{_img_src(img)}" style="width:100%;border-radius:16px;margin-bottom:1rem;max-height:280px;object-fit:cover;" alt="{disp}"/>'

    bg, fg = TYPE_BADGE_COLORS.get(info.type, ("#EEE", "#333"))
    peak = ", ".join(info.seasonal_peak) if info.seasonal_peak else t("enc_varies", lang)

    return f"""# {disp}

{ref_html}

<span style="background:{bg};color:{fg};padding:4px 12px;border-radius:8px;font-size:0.8rem;font-weight:700;text-transform:uppercase;">{info.type.value}</span>

| {t("enc_attribute", lang)} | {t("enc_detail", lang)} |
|-----------|--------|
| **{t("enc_pathogen", lang)}** | {info.pathogen} |
| **{t("enc_severity", lang)}** | {info.severity.value} |
| **{t("enc_urgency", lang)}** | {info.urgency.value} |
| **{t("enc_peak_season", lang)}** | {peak} |

## {t("enc_symptoms", lang)}
{chr(10).join('- ' + s for s in info.symptoms)}

## {t("enc_causes", lang)}
{chr(10).join('- ' + c for c in info.causes)}

## {t("enc_treatment", lang)}
{chr(10).join(f'{i+1}. {t}' for i, t in enumerate(info.treatment))}

## {t("enc_prevention", lang)}
{chr(10).join('- ' + p for p in info.prevention)}
"""


def render_calendar(lang: str = LANG_EN) -> str:
    blocks = []
    risk_lbl = t("calendar_risk", lang)
    for entry in seasonal_calendar(lang):
        blocks.append(f"""
        <div class="mh-calendar-card">
            <strong style="color:#1B5E20;font-size:1.05rem;">{entry['season']}</strong>
            <span style="color:#F9A825;margin-left:10px;font-weight:600;">{entry['months']}</span>
            <p style="margin:0.5rem 0 0.3rem;color:#666;">{risk_lbl}: {entry['risk']}</p>
            <ul style="margin:0.3rem 0 0;padding-left:1.3rem;color:#333;line-height:1.6;">
                {''.join(f'<li style="margin-bottom:0.25rem;">{a}</li>' for a in entry['activities'])}
            </ul>
        </div>""")
    return "".join(blocks)


def render_weather_tips(lang: str = LANG_EN) -> str:
    blocks = []
    for tip in weather_tips(lang):
        blocks.append(f"""
        <div class="mh-weather-card">
            <strong style="color:#1B5E20;font-size:1rem;">{tip['icon']} {tip['condition']}</strong>
            <p style="margin:0.45rem 0 0;color:#444;line-height:1.55;">{tip['tip']}</p>
        </div>""")
    return "".join(blocks)


def compare(disease_a: str, disease_b: str) -> str:
    return get_predictor().compare_diseases(disease_a, disease_b)


CHAT_TYPING_HTML = (
    '<span class="mh-typing-dots" aria-label="Thinking">'
    "<i></i><i></i><i></i></span>"
)


def chatbot_reply(message: str, history: list, lang: str, scan_ctx: dict | None):
    """Stream chat: show user message, animated dots, then type out the reply."""
    if not message or not str(message).strip():
        yield history, ""
        return

    history = list(history or [])
    user_text = str(message).strip()
    history.append({"role": "user", "content": user_text})
    yield history, ""

    history.append({"role": "assistant", "content": CHAT_TYPING_HTML})
    yield history, ""

    bot = get_chatbot()
    assistant_text = ""
    got_token = False

    try:
        for chunk in bot.chat_stream(user_text, lang=lang, scan_context=scan_ctx):
            if not chunk:
                continue
            got_token = True
            assistant_text += chunk
            history[-1] = {"role": "assistant", "content": assistant_text}
            yield history, ""
    except Exception:
        got_token = False

    if not got_token:
        fallback = bot._ollama_unavailable_response(lang)
        history[-1] = {"role": "assistant", "content": fallback}
        yield history, ""


def chat_welcome(lang: str) -> list:
    msg = t("chat_welcome_sw", lang) if lang == LANG_SW else t("chat_welcome_en", lang)
    return [{"role": "assistant", "content": msg}]


def scan_header_html(lang: str) -> str:
    return f"""
    <div class="mh-app-header">
        <div class="mh-app-icon">🔬</div>
        <div>
            <h3>{t("scan_title", lang)}</h3>
            <p>{t("scan_subtitle", lang)}</p>
        </div>
    </div>
    """


def chat_header_html(lang: str) -> str:
    return f"""
    <div class="mh-app-header">
        <div class="mh-app-icon">💬</div>
        <div>
            <h3>{t("chat_title", lang)}</h3>
            <p>{t("chat_subtitle", lang)}</p>
        </div>
    </div>
    """


def awaiting_gauge_html(lang: str) -> str:
    return f"""<div class="mh-result"><p class="mh-result-label">{t("scan_awaiting", lang)}</p>
    <p style="color:#666;margin:0;">{t("scan_awaiting_hint", lang)}</p></div>"""


def footer_html(lang: str) -> str:
    return f"""
    <div class="mh-footer">
        <strong>{t("app_name", lang)} AI</strong>
        <p>{t("footer_tagline", lang)}</p>
    </div>
    """


def about_markdown(predictor, lang: str) -> str:
    hero_scan = UI_DIR / "hero_scan.jpg"
    about_img = ""
    if hero_scan.exists():
        about_img = f'<img src="{_img_src(hero_scan)}" style="width:100%;border-radius:16px;margin-bottom:1.5rem;max-height:240px;object-fit:cover;"/>'
    classes = ", ".join(predictor.class_names)
    ref_count = len(list(ASSETS_DIR.rglob("*.*"))) if ASSETS_DIR.exists() else 0
    return f"""
{about_img}

### {t("about_title", lang)}

{t("about_desc", lang)}

| | |
|---|---|
| **{'Madarasa' if lang == LANG_SW else 'Trained classes'}** | {classes} |
| **Model** | MobileNet (224×224) |
| **Dataset** | 1,728 real field images, 11 classes |
| **Status** | {predictor.status_message} |
| **Reference library** | {ref_count} verified samples |
"""


def apply_language(lang: str, predictor, scan_ctx: dict | None = None):
    """Update all UI strings when language changes."""
    lang = lang if lang in (LANG_EN, LANG_SW) else LANG_EN
    labels = tab_labels(lang)
    enc_val = disease_names[0] if (disease_names := list_disease_names()) else None
    return (
        lang,
        build_navbar_html(predictor, lang) + build_landing_page_html(predictor, len(predictor.class_names), lang),
        gr.update(label=t("language", lang)),
        gr.update(label=labels["home"]),
        gr.update(label=labels["scan"]),
        gr.update(label=labels["chat"]),
        gr.update(label=labels["gallery"]),
        gr.update(label=labels["learn"]),
        gr.update(label=labels["tools"]),
        gr.update(label=labels["compare"]),
        gr.update(label=labels["about"]),
        scan_header_html(lang),
        chat_header_html(lang),
        gr.update(label=t("scan_upload_label", lang)),
        gr.update(value=t("scan_btn", lang)),
        gr.update(value=awaiting_gauge_html(lang)),
        gr.update(value=t("scan_diagnosis_placeholder", lang)),
        gr.update(label=t("prob_label", lang)),
        gr.update(value=f"### {t('gallery_title', lang)}"),
        gr.update(label=t("learn_select", lang)),
        gr.update(value=f"### {t('calendar_title', lang)}"),
        gr.update(value=render_calendar(lang)),
        gr.update(value=f"### {t('weather_title', lang)}"),
        gr.update(value=render_weather_tips(lang)),
        gr.update(value=load_gallery_html(lang)),
        gr.update(value=f"### {t('compare_title', lang)}"),
        gr.update(label=t("compare_a", lang)),
        gr.update(label=t("compare_b", lang)),
        gr.update(value=t("compare_btn", lang)),
        gr.update(placeholder=t("chat_placeholder", lang)),
        gr.update(value=t("send_btn", lang)),
        gr.update(value=t("clear_chat", lang)),
        chat_welcome(lang),
        gr.update(value=encyclopedia_entry(enc_val, lang) if enc_val else ""),
        about_markdown(predictor, lang),
        footer_html(lang),
    )


def build_app() -> gr.Blocks:
    predictor = get_predictor()
    disease_names = list_disease_names()
    example_paths = load_example_images()
    labels = tab_labels(LANG_EN)

    with gr.Blocks(title="Maize Health — AI Crop Diagnosis") as demo:
        lang_state = gr.State(LANG_EN)
        last_scan_state = gr.State(None)

        with gr.Row():
            lang_select = gr.Radio(
                choices=[(t("lang_en", LANG_EN), LANG_EN), (t("lang_sw", LANG_SW), LANG_SW)],
                value=LANG_EN,
                label=t("language", LANG_EN),
                scale=1,
            )

        with gr.Tabs():
            tab_home = gr.Tab(labels["home"], id="home")
            with tab_home:
                home_html = gr.HTML(
                    build_navbar_html(predictor, LANG_EN)
                    + build_landing_page_html(predictor, len(predictor.class_names), LANG_EN)
                )

            tab_scan = gr.Tab(labels["scan"], id="diagnose")
            with tab_scan:
                scan_header = gr.HTML(scan_header_html(LANG_EN))

                with gr.Row(equal_height=False):
                    with gr.Column(scale=5, min_width=340):
                        img_input = gr.Image(
                            label=t("scan_upload_label", LANG_EN),
                            type="pil",
                            sources=["upload", "webcam"],
                            height=400,
                        )
                        if example_paths:
                            gr.Examples(
                                examples=example_paths,
                                inputs=[img_input],
                                label=t("scan_examples", LANG_EN),
                                examples_per_page=6,
                            )
                        diagnose_btn = gr.Button(
                            t("scan_btn", LANG_EN),
                            variant="primary",
                            size="lg",
                            elem_id="analyze-btn",
                        )

                    with gr.Column(scale=5, min_width=340):
                        gauge_out = gr.HTML(value=awaiting_gauge_html(LANG_EN))
                        prob_chart = gr.Label(label=t("prob_label", LANG_EN), num_top_classes=6)

                with gr.Row():
                    with gr.Column():
                        diagnosis_out = gr.Markdown(value=t("scan_diagnosis_placeholder", LANG_EN))
                    with gr.Column():
                        treatment_out = gr.Markdown(value="")

                def on_diagnose(image, lang):
                    return diagnose(image, lang)

                diagnose_btn.click(
                    on_diagnose,
                    [img_input, lang_state],
                    [diagnosis_out, treatment_out, gauge_out, prob_chart, last_scan_state],
                )
                img_input.change(
                    on_diagnose,
                    [img_input, lang_state],
                    [diagnosis_out, treatment_out, gauge_out, prob_chart, last_scan_state],
                )

            tab_chat = gr.Tab(labels["chat"], id="chat")
            with tab_chat:
                chat_header = gr.HTML(chat_header_html(LANG_EN))
                chatbot = gr.Chatbot(
                    value=chat_welcome(LANG_EN),
                    height=480,
                    show_label=False,
                    elem_id="mahindai-chatbot",
                    elem_classes="mahindai-chat-light",
                    layout="bubble",
                    render_markdown=True,
                    sanitize_html=False,
                    feedback_options=None,
                    autoscroll=True,
                )
                with gr.Row():
                    chat_input = gr.Textbox(
                        placeholder=t("chat_placeholder", LANG_EN),
                        show_label=False,
                        scale=8,
                        container=False,
                    )
                    chat_send = gr.Button(t("send_btn", LANG_EN), variant="primary", scale=1)
                    chat_clear = gr.Button(t("clear_chat", LANG_EN), variant="secondary", scale=1)

                chat_send.click(
                    chatbot_reply,
                    [chat_input, chatbot, lang_state, last_scan_state],
                    [chatbot, chat_input],
                    show_progress="hidden",
                )
                chat_input.submit(
                    chatbot_reply,
                    [chat_input, chatbot, lang_state, last_scan_state],
                    [chatbot, chat_input],
                    show_progress="hidden",
                )
                chat_clear.click(
                    lambda lang: chat_welcome(lang),
                    [lang_state],
                    [chatbot],
                )

            tab_gallery = gr.Tab(labels["gallery"], id="gallery")
            with tab_gallery:
                gallery_md = gr.Markdown(f"### {t('gallery_title', LANG_EN)}")
                gallery_items = load_gallery_items()
                if gallery_items:
                    gr.Gallery(
                        value=gallery_items,
                        label=t("gallery_label", LANG_EN),
                        columns=4,
                        rows=4,
                        height=520,
                        object_fit="cover",
                        show_label=True,
                        allow_preview=True,
                    )
                gallery_html = gr.HTML(load_gallery_html(LANG_EN))

            tab_learn = gr.Tab(labels["learn"], id="encyclopedia")
            with tab_learn:
                enc_select = gr.Dropdown(
                    choices=disease_names,
                    value=disease_names[0],
                    label=t("learn_select", LANG_EN),
                )
                enc_out = gr.Markdown()
                enc_select.change(encyclopedia_entry, [enc_select, lang_state], [enc_out])
                demo.load(encyclopedia_entry, [enc_select, lang_state], [enc_out])

            tab_tools = gr.Tab(labels["tools"], id="calendar")
            with tab_tools:
                with gr.Row():
                    with gr.Column():
                        cal_md = gr.Markdown(f"### {t('calendar_title', LANG_EN)}")
                        calendar_html = gr.HTML(render_calendar(LANG_EN))
                    with gr.Column():
                        weather_md = gr.Markdown(f"### {t('weather_title', LANG_EN)}")
                        weather_html = gr.HTML(render_weather_tips(LANG_EN))

            tab_compare = gr.Tab(labels["compare"], id="compare")
            with tab_compare:
                compare_md = gr.Markdown(f"### {t('compare_title', LANG_EN)}")
                with gr.Row():
                    cmp_a = gr.Dropdown(choices=disease_names, value=disease_names[0], label=t("compare_a", LANG_EN))
                    cmp_b = gr.Dropdown(
                        choices=disease_names,
                        value=disease_names[1] if len(disease_names) > 1 else disease_names[0],
                        label=t("compare_b", LANG_EN),
                    )
                cmp_btn = gr.Button(t("compare_btn", LANG_EN), variant="secondary", size="lg")
                cmp_out = gr.Markdown()
                cmp_btn.click(compare, [cmp_a, cmp_b], [cmp_out])

            tab_about = gr.Tab(labels["about"], id="about")
            with tab_about:
                about_out = gr.Markdown(about_markdown(predictor, LANG_EN))

        footer_out = gr.HTML(footer_html(LANG_EN))

        def on_lang_change(lang, scan_ctx):
            return apply_language(lang, predictor, scan_ctx)

        lang_select.change(
            on_lang_change,
            [lang_select, last_scan_state],
            [
                lang_state,
                home_html,
                lang_select,
                tab_home,
                tab_scan,
                tab_chat,
                tab_gallery,
                tab_learn,
                tab_tools,
                tab_compare,
                tab_about,
                scan_header,
                chat_header,
                img_input,
                diagnose_btn,
                gauge_out,
                diagnosis_out,
                prob_chart,
                gallery_md,
                enc_select,
                cal_md,
                calendar_html,
                weather_md,
                weather_html,
                gallery_html,
                compare_md,
                cmp_a,
                cmp_b,
                cmp_btn,
                chat_input,
                chat_send,
                chat_clear,
                chatbot,
                enc_out,
                about_out,
                footer_out,
            ],
        )

    return demo


if __name__ == "__main__":
    from ollama_client import get_ollama_status

    ai_status = get_ollama_status()
    print(f"[MahindAI] AI reachable={ai_status.get('reachable')} base={ai_status.get('active_base')}")
    bot = get_chatbot()
    if bot._rag is not None:
        bot._rag.warmup()
    app = build_app()
    port = int(os.environ.get("GRADIO_SERVER_PORT", "7860"))
    app.launch(
        server_name="0.0.0.0",
        server_port=port,
        share=False,
        css=CUSTOM_CSS,
        head=FORCE_LIGHT_HEAD,
        theme=gr.themes.Soft(
            primary_hue=gr.themes.colors.green,
            secondary_hue=gr.themes.colors.amber,
            neutral_hue=gr.themes.colors.gray,
            font=gr.themes.GoogleFont("DM Sans"),
        ).set(
            body_background_fill="#F4F7F4",
            body_background_fill_dark="#F4F7F4",
            body_text_color="#1A1A1A",
            body_text_color_dark="#1A1A1A",
            body_text_color_subdued="#444444",
            body_text_color_subdued_dark="#444444",
            background_fill_primary="#FFFFFF",
            background_fill_primary_dark="#FFFFFF",
            background_fill_secondary="#F0F4F0",
            background_fill_secondary_dark="#F0F4F0",
            block_background_fill="#FFFFFF",
            block_background_fill_dark="#FFFFFF",
            block_label_text_color="#1A1A1A",
            block_label_text_color_dark="#1A1A1A",
            block_title_text_color="#0D3B1E",
            block_title_text_color_dark="#0D3B1E",
            input_background_fill="#FFFFFF",
            input_background_fill_dark="#FFFFFF",
            panel_background_fill="#FFFFFF",
            panel_background_fill_dark="#FFFFFF",
            color_accent_soft="#E8F5E9",
            color_accent_soft_dark="#E8F5E9",
            border_color_primary="#DCEADC",
            border_color_primary_dark="#DCEADC",
        ),
        allowed_paths=[str(BACKEND_ROOT.resolve()), str(ASSETS_DIR.resolve()), str(UI_DIR.resolve())],
    )
