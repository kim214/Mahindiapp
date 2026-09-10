"""
UI translations — English and Kiswahili for Maize Health.
"""

from __future__ import annotations

from typing import Any

LANG_EN = "en"
LANG_SW = "sw"

SUPPORTED = (LANG_EN, LANG_SW)

AI_NAME = "Mahindai"

STRINGS: dict[str, dict[str, str]] = {
    # ── Global ──
    "app_name": {"en": "Maize Health", "sw": "Afya ya Mahindi"},
    "language": {"en": "Language", "sw": "Lugha"},
    "lang_en": {"en": "English", "sw": "Kiingereza"},
    "lang_sw": {"en": "Kiswahili", "sw": "Kiswahili"},
    "badge_demo": {"en": "Demo Mode", "sw": "Hali ya Majaribio"},
    "badge_ai": {"en": "AI Active", "sw": "AI Inafanya Kazi"},
    # ── Tabs ──
    "tab_home": {"en": "Home", "sw": "Nyumbani"},
    "tab_scan": {"en": "Scan App", "sw": "Changanua"},
    "tab_chat": {"en": "Mahindai", "sw": "Mahindai"},
    "tab_gallery": {"en": "Gallery", "sw": "Picha"},
    "tab_learn": {"en": "Learn", "sw": "Jifunze"},
    "tab_tools": {"en": "Field Tools", "sw": "Zana za Shamba"},
    "tab_compare": {"en": "Compare", "sw": "Linganisha"},
    "tab_about": {"en": "About", "sw": "Kuhusu"},
    # ── Scan ──
    "scan_title": {"en": "Leaf Disease Scanner", "sw": "Kichanganuzi cha Magonjwa ya Majani"},
    "scan_subtitle": {
        "en": "Upload or photograph a maize leaf — on mobile browser use Upload/Take Photo (camera needs HTTPS)",
        "sw": "Pakia au piga picha ya jani la mahindi — kwenye simu tumia Pakia/Piga Picha",
    },
    "scan_upload_label": {"en": "Maize Leaf Photo", "sw": "Picha ya Jani la Mahindi"},
    "scan_examples": {"en": "Try real field samples", "sw": "Jaribu picha halisi za shambani"},
    "scan_btn": {"en": "Analyze Plant Health", "sw": "Changanua Afya ya Mmea"},
    "scan_awaiting": {"en": "Awaiting scan", "sw": "Inasubiri picha"},
    "scan_awaiting_hint": {
        "en": "Results appear here instantly after upload.",
        "sw": "Matokeo yanaonekana hapa baada ya kupakia picha.",
    },
    "scan_diagnosis_placeholder": {
        "en": "### Diagnosis details will appear here",
        "sw": "### Maelezo ya utambuzi yataonekana hapa",
    },
    "scan_upload_prompt": {
        "en": "### Upload a maize leaf photo to begin",
        "sw": "### Pakia picha ya jani la mahindi kuanza",
    },
    "scan_rejected_title": {
        "en": "Not a plant photo",
        "sw": "Si picha ya mmea",
    },
    "scan_rejected_hint": {
        "en": "Use a close-up of a maize leaf with good lighting. People, objects, and scenery are not accepted.",
        "sw": "Tumia picha ya karibu ya jani la mahindi kwenye mwanga mzuri. Watu, vitu, na mandhari hazikubaliwi.",
    },
    "prob_label": {"en": "Prediction breakdown", "sw": "Mgawanyo wa utabiri"},
    # ── Chat ──
    "chat_title": {"en": "Mahindai", "sw": "Mahindai"},
    "chat_subtitle": {
        "en": "Your maize farming assistant — ask in English or Kiswahili",
        "sw": "Msaidizi wako wa kilimo cha mahindi — uliza kwa Kiingereza au Kiswahili",
    },
    "chat_placeholder": {
        "en": "Message Mahindai about diseases, pests, planting…",
        "sw": "Mtumie Mahindai kuhusu magonjwa, wadudu, upandaji…",
    },
    "chat_welcome_en": {
        "en": "Hello! I'm **Mahindai**, your maize farming assistant. Ask me about diseases, pests, nutrients, or how to use this app.",
        "sw": "Hello! I'm **Mahindai**, your maize farming assistant. Ask me about diseases, pests, nutrients, or how to use this app.",
    },
    "chat_welcome_sw": {
        "en": "Habari! Mimi ni **Mahindai**, msaidizi wako wa kilimo cha mahindi. Uliza kuhusu magonjwa, wadudu, virutubisho, au jinsi ya kutumia programu.",
        "sw": "Habari! Mimi ni **Mahindai**, msaidizi wako wa kilimo cha mahindi. Uliza kuhusu magonjwa, wadudu, virutubisho, au jinsi ya kutumia programu.",
    },
    # ── Gallery ──
    "gallery_title": {
        "en": "Field reference library — real maize conditions from African farms",
        "sw": "Maktaba ya picha za shambani — hali halisi za mahindi kutoka shamba za Afrika",
    },
    "gallery_label": {
        "en": "Field reference photos — click to enlarge",
        "sw": "Picha za marejeleo — bofya kukuza",
    },
    # ── Learn ──
    "learn_select": {"en": "Browse condition", "sw": "Chagua hali"},
    # ── Tools ──
    "calendar_title": {"en": "Growing calendar", "sw": "Kalenda ya kilimo"},
    "weather_title": {"en": "Weather guide", "sw": "Mwongozo wa hali ya hewa"},
    # ── Compare ──
    "compare_title": {"en": "Side-by-side condition comparison", "sw": "Linganisha hali mbili"},
    "compare_a": {"en": "Condition A", "sw": "Hali A"},
    "compare_b": {"en": "Condition B", "sw": "Hali B"},
    "compare_btn": {"en": "Compare conditions", "sw": "Linganisha"},
    # ── Landing ──
    "hero_title_1": {"en": "Protect your maize with", "sw": "Linda mahindi yako kwa"},
    "hero_title_2": {"en": "AI-powered crop health", "sw": "afya ya mazao inayoendeshwa na AI"},
    "hero_tagline": {
        "en": "Snap a leaf photo and get instant disease diagnosis, treatment plans, and field advice — built for East African farmers using 1,700+ real field images.",
        "sw": "Piga picha ya jani na upate utambuzi wa magonjwa, mpango wa matibabu, na ushauri wa shambani — kwa wakulima wa Afrika Mashariki, tumia picha 1,700+ za shambani.",
    },
    "cta_scan": {"en": "→ Open the Scan App tab to start", "sw": "→ Fungua kichupo cha Changanua kuanza"},
    "cta_free": {"en": "Free · No signup required", "sw": "Bure · Hakuna usajili"},
    "how_title": {"en": "How it works", "sw": "Jinsi inavyofanya kazi"},
    "how_sub": {
        "en": "Three simple steps — from photo to field-ready action plan",
        "sw": "Hatua tatu rahisi — kutoka picha hadi mpango wa shambani",
    },
    "features_title": {"en": "Everything you need in one app", "sw": "Kila kitu unachohitaji katika programu moja"},
    "features_sub": {
        "en": "From scanning to seasonal planning — your complete maize health toolkit",
        "sw": "Kutoka kuchanganua hadi mpango wa msimu — zana kamili ya afya ya mahindi",
    },
    # ── Result labels ──
    "result_label": {"en": "Diagnosis Result", "sw": "Matokeo ya Utambuzi"},
    "confidence": {"en": "confidence", "sw": "uhakika"},
    "severity": {"en": "severity", "sw": "ukali"},
    "overview": {"en": "Overview", "sw": "Muhtasari"},
    "treatment": {"en": "Recommended Treatment", "sw": "Matibabu Yanayopendekezwa"},
    "prevention": {"en": "Prevention", "sw": "Kinga"},
    "symptoms": {"en": "Key Symptoms", "sw": "Dalili Kuu"},
    "ai_advice": {"en": "AI Field Advice", "sw": "Ushauri wa AI wa Shambani"},
    # ── Landing steps & features ──
    "step1_title": {"en": "Snap a photo", "sw": "Piga picha"},
    "step1_desc": {
        "en": "Take a clear close-up of the affected maize leaf in natural daylight.",
        "sw": "Piga picha wazi ya jani la mahindi lililoathirika kwa mwanga wa jua.",
    },
    "step2_title": {"en": "AI analyzes", "sw": "AI inachanganua"},
    "step2_desc_en": {
        "en": "Smart analysis engine identifies pests, diseases, and nutrient deficiencies in seconds.",
        "sw": "Injini ya uchanganuzi inatambua wadudu, magonjwa, na upungufu wa virutubisho kwa sekunde.",
    },
    "step2_desc_model": {
        "en": "MobileNet · {n} classes trained identifies pests, diseases, and nutrient deficiencies in seconds.",
        "sw": "MobileNet · madarasa {n} yaliyofunzwa inatambua wadudu, magonjwa, na upungufu wa virutubisho kwa sekunde.",
    },
    "step3_title": {"en": "Get treatment", "sw": "Pata matibabu"},
    "step3_desc": {
        "en": "Receive confidence scores, symptoms, and step-by-step treatment advice instantly.",
        "sw": "Pata alama za uhakika, dalili, na ushauri wa matibabu mara moja.",
    },
    "metric_conditions": {"en": "Conditions detected", "sw": "Hali zinazotambuliwa"},
    "metric_scan_time": {"en": "Scan time", "sw": "Muda wa kuchanganua"},
    "metric_training": {"en": "Training images", "sw": "Picha za mafunzo"},
    "metric_android": {"en": "Android ready", "sw": "Inafaa kwa Android"},
    "trust_classes": {"en": "Trained disease classes", "sw": "Mada za magonjwa yaliyofunzwa"},
    "trust_accuracy": {"en": "Model accuracy", "sw": "Usahihi wa mfano"},
    "trust_photos": {"en": "Real field photos", "sw": "Picha halisi za shambani"},
    "trust_instant": {"en": "Instant diagnosis", "sw": "Utambuzi wa papo hapo"},
    "feat_scan": {"en": "Instant Scan", "sw": "Uchanganuzi wa Haraka"},
    "feat_scan_desc": {
        "en": "Snap a leaf photo — AI identifies pests, diseases & nutrient issues in seconds.",
        "sw": "Piga picha ya jani — AI inatambua wadudu, magonjwa na upungufu wa virutubisho kwa sekunde.",
    },
    "feat_treat": {"en": "Treatment Plans", "sw": "Mipango ya Matibabu"},
    "feat_treat_desc": {
        "en": "Get step-by-step remedies tailored to each condition found in your field.",
        "sw": "Pata hatua za matibabu kulingana na hali iliyogunduliwa shambani mwako.",
    },
    "feat_cal": {"en": "Field Calendar", "sw": "Kalenda ya Shamba"},
    "feat_cal_desc": {
        "en": "Seasonal planting & scouting guide optimized for East Africa.",
        "sw": "Mwongozo wa upandaji na ukaguzi wa msimu kwa Afrika Mashariki.",
    },
    "feat_data": {"en": "Real Field Data", "sw": "Data Halisi ya Shambani"},
    "feat_data_desc": {
        "en": "Trained on 1,700+ real maize images from African farms.",
        "sw": "Imefunzwa kwa picha 1,700+ za mahindi kutoka shamba za Afrika.",
    },
    "feat_chat": {"en": "Chat with Mahindai", "sw": "Ongea na Mahindai"},
    "feat_chat_desc": {
        "en": "Mahindai answers in English or Kiswahili — your personal maize expert.",
        "sw": "Mahindai anajibu kwa Kiingereza au Kiswahili — mtaalamu wako wa mahindi.",
    },
    "phone_scanner": {"en": "Maize Health Scanner", "sw": "Kichanganuzi cha Afya ya Mahindi"},
    "phone_detected": {"en": "Fall Armyworm detected", "sw": "Funza wa Jeshi amegunduliwa"},
    "phone_confidence": {"en": "87% confidence · Treatment ready", "sw": "87% uhakika · Matibabu yapo tayari"},
    "footer_tagline": {
        "en": "Empowering East African farmers with instant crop intelligence · MobileNet · TensorFlow · Gradio",
        "sw": "Kuwezesha wakulima wa Afrika Mashariki kwa uchambuzi wa papo hapo · MobileNet · TensorFlow · Gradio",
    },
    "about_title": {"en": "Maize Health AI Platform", "sw": "Jukwaa la AI la Afya ya Mahindi"},
    "about_desc": {
        "en": "An end-to-end crop health system combining **MobileNet deep learning** with a rich disease knowledge base — designed for maize farmers in East Africa.",
        "sw": "Mfumo kamili wa afya ya mazao unaounganisha **MobileNet** na hifadhidata ya magonjwa — kwa wakulima wa mahindi Afrika Mashariki.",
    },
    "send_btn": {"en": "Send", "sw": "Tuma"},
    "clear_chat": {"en": "Clear chat", "sw": "Futa mazungumzo"},
    # ── Phase 3: scan context ──
    "scan_context_title": {"en": "Last scan linked to chat", "sw": "Uchanganuzi wa mwisho umeunganishwa na mazungumzo"},
    "scan_context_none": {
        "en": "Scan a leaf in the **Scan App** tab — the AI assistant will remember your result for personalized advice.",
        "sw": "Changanua jani kwenye kichupo cha **Changanua** — msaidizi wa AI atakumbuka matokeo yako kwa ushauri maalum.",
    },
    "scan_context_hint": {
        "en": "Try: “What should I do about my scan?” or “Explain my diagnosis”",
        "sw": "Jaribu: “Nifanye nini kuhusu uchanganuzi wangu?” au “Eleza utambuzi wangu”",
    },
    "chat_welcome_scan": {
        "en": "Hello! I see your last scan detected **{disease}** ({confidence}% confidence). Ask me what to do next, or ask about any maize topic.",
        "sw": "Habari! Uchanganuzi wako wa mwisho ulitambua **{disease}** (uhakika {confidence}%). Uliza hatua inayofuata, au kuhusu mahindi kwa ujumla.",
    },
    # ── Encyclopedia labels ──
    "enc_not_found": {"en": "Condition not found.", "sw": "Hali haijapatikana."},
    "enc_symptoms": {"en": "Symptoms", "sw": "Dalili"},
    "enc_causes": {"en": "Causes", "sw": "Sababu"},
    "enc_treatment": {"en": "Treatment", "sw": "Matibabu"},
    "enc_prevention": {"en": "Prevention", "sw": "Kinga"},
    "enc_attribute": {"en": "Attribute", "sw": "Sifa"},
    "enc_detail": {"en": "Detail", "sw": "Maelezo"},
    "enc_pathogen": {"en": "Pathogen", "sw": "Kichochezi"},
    "enc_severity": {"en": "Severity", "sw": "Ukali"},
    "enc_urgency": {"en": "Urgency", "sw": "Uharaka"},
    "enc_peak_season": {"en": "Peak Season", "sw": "Msimu wa Kilele"},
    "enc_varies": {"en": "Varies", "sw": "Hutofautiana"},
    "calendar_risk": {"en": "Risk level", "sw": "Kiwango cha hatari"},
    "gallery_severity": {"en": "Severity", "sw": "Ukali"},
}


def t(key: str, lang: str = LANG_EN, **fmt: Any) -> str:
    """Translate a string key; optional format kwargs."""
    lang = lang if lang in SUPPORTED else LANG_EN
    entry = STRINGS.get(key, {})
    text = entry.get(lang) or entry.get(LANG_EN) or key
    if fmt:
        try:
            return text.format(**fmt)
        except (KeyError, ValueError):
            return text
    return text


def tab_labels(lang: str) -> dict[str, str]:
    return {
        "home": f"🏠 {t('tab_home', lang)}",
        "scan": f"📷 {t('tab_scan', lang)}",
        "chat": f"💬 {t('tab_chat', lang)}",
        "gallery": f"🖼️ {t('tab_gallery', lang)}",
        "learn": f"📚 {t('tab_learn', lang)}",
        "tools": f"🌾 {t('tab_tools', lang)}",
        "compare": f"⚖️ {t('tab_compare', lang)}",
        "about": f"ℹ️ {t('tab_about', lang)}",
    }


def seasonal_calendar(lang: str) -> list[dict[str, str]]:
    """Bilingual growing calendar entries."""
    from disease_db import SEASONAL_CALENDAR

    sw_map = {
        "Long Rains Planting": {
            "season": "Upandaji wa Mvua Kubwa",
            "activities": [
                "Maandalizi ya shamba na upandaji wa mapema",
                "Weka mbolea ya msingi (DAP) wakati wa kupanda",
                "Fuatilia MSV na funza wa jeshi mapema",
            ],
            "risk": "Wastani — shinikizo la wadudu na virusi mapema",
        },
        "Long Rains Growth": {
            "season": "Ukuaji wa Mvua Kubwa",
            "activities": [
                "Weka CAN/ureia jinsi mmea unavyofika magotini",
                "Fuatilia ugonjwa wa majani na doa la kijivu",
                "Ondoa magugu kabla ya majani kufunika",
            ],
            "risk": "Juu — magonjwa ya fangasi huongezeka kwenye unyevu",
        },
        "Long Rains Harvest": {
            "season": "Mavuno ya Mvua Kubwa",
            "activities": [
                "Vuna mahindi kwa unyevu wa 18–20%",
                "Kausha nafaka hadi 13% kwa uhifadhi",
                "Simamia mabaki ya mazao kupunguza vichochezi",
            ],
            "risk": "Chini — zingatia wadudu wa ghala (viroboto)",
        },
        "Short Rains Planting": {
            "season": "Upandaji wa Mvua Fupi",
            "activities": [
                "Upandaji wa msimu wa pili pale mvua inaporuhusu",
                "Tumia aina za ukomavu mfupi",
                "Fuatilia funza wa jeshi tangu machipuka",
            ],
            "risk": "Wastani — funza wa jeshi na kutu",
        },
        "Short Rains Harvest": {
            "season": "Mavuno ya Mvua Fupi",
            "activities": [
                "Vuna kabla ya msongo wa ukame",
                "Panga mzunguko wa mazao kwa msimu ujao",
                "Jaribu udongo na ramani ya shamba",
            ],
            "risk": "Chini hadi wastani — hatari ya ukame",
        },
    }
    out = []
    for entry in SEASONAL_CALENDAR:
        if lang == LANG_SW and entry["season"] in sw_map:
            tr = sw_map[entry["season"]]
            out.append({
                "season": tr["season"],
                "months": entry["months"],
                "activities": tr["activities"],
                "risk": tr["risk"],
            })
        else:
            out.append(entry)
    return out


def weather_tips(lang: str) -> list[dict[str, str]]:
    from disease_db import WEATHER_TIPS

    sw_map = {
        "High humidity (>80%)": {
            "condition": "Unyevu mkubwa (>80%)",
            "tip": "Magonjwa ya fangasi (NCLB, Doa la Kijivu) huenea haraka. Fuatilia kila siku na fikiria dawa ya kinga kwa aina zinazohatarishwa.",
        },
        "Warm nights (18–25°C)": {
            "condition": "Usiku wa joto (18–25°C)",
            "tip": "Vikundi vya funza wa jeshi huwa hai zaidi. Angalia whorl asubuhi kwa frass na uharibifu.",
        },
        "Heavy rainfall": {
            "condition": "Mvua kubwa",
            "tip": "Epuka dawa ya majani — subiri majani yakauke. Hakikisha mtiririko wa maji kuepuka msongo wa mizizi.",
        },
        "Dry spell / drought": {
            "condition": "Ukame / ukosefu wa mvua",
            "tip": "Mimea katika msongo wa ukame huathirika zaidi na wadudu. Prioritize umwagiliaji katika hatua muhimu (tasseling/silking).",
        },
        "Cool mornings with dew": {
            "condition": "Asubuhi baridi na umande",
            "tip": "Kutu ya kawaida huota kwenye umande. Angalia majani ya chini kwa vipele vya mapema.",
        },
        "Windy conditions": {
            "condition": "Upepo mkali",
            "tip": "Spores za kutu na funza wa jeshi huenea kwa upepo. Fuatilia mashamba chini ya upepo kutoka maeneo yaliyoambukizwa.",
        },
    }
    out = []
    for tip in WEATHER_TIPS:
        if lang == LANG_SW and tip["condition"] in sw_map:
            tr = sw_map[tip["condition"]]
            out.append({**tip, "condition": tr["condition"], "tip": tr["tip"]})
        else:
            out.append(tip)
    return out
