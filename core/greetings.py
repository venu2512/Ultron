"""Startup greetings and pre-action acknowledgments for Ultron."""
from __future__ import annotations

import random

from core.language import detect_speech_language
from memory.config_manager import get_user_name


def get_pre_action_acknowledgment(user_text: str, fn_name: str = "", fn_args: dict | None = None) -> str:
    """Generate an immediate verbal acknowledgment in English, Hindi, or Tamil."""
    name = (get_user_name() or "Venu").strip() or "Venu"
    lang = detect_speech_language(user_text)

    t_lower = (user_text or "").lower()
    fn = (fn_name or "").lower()

    ack_table = {
        "market": {
            "hi": [
                f"Theek hai {name}, ek second ruko, market ka data nikal raha hoon.",
                f"Haan {name}, ruko zara, aaj ka stock market check kar raha hoon.",
                f"Bilkul {name}, ek minute ruko, bazaar ki taaza updates la raha hoon.",
            ],
            "ta": [
                f"சரி {name}, ஒரு நிமிடம் இருங்கள், இன்றைய சந்தை தகவலை எடுக்கிறேன்.",
                f"உடனே பார்க்கிறேன் {name}, ஒரு நொடி காத்திருங்கள், பங்குச் சந்தை நிலவரத்தை சரிபார்க்கிறேன்.",
            ],
            "en": [
                f"Sure {name}, wait a minute, pulling up today's market telemetry now.",
                f"On it {name}, give me a moment, checking the latest stock market feeds.",
                f"Right away {name}, hold on a second, gathering market data for you.",
            ],
        },
        "travel": {
            "hi": [
                f"Theek hai {name}, ek second ruko, flights check kar raha hoon.",
                f"Haan {name}, ruko zara, Delhi se Mumbai aur baaki routes ke rates nikal raha hoon.",
            ],
            "ta": [
                f"சரி {name}, ஒரு நொடி இருங்கள், விமான விவரங்களைச் சரிபார்க்கிறேன்.",
                f"உடனே பார்க்கிறேன் {name}, பயணத் தகவல்களை எடுத்து வருகிறேன்.",
            ],
            "en": [
                f"Sure {name}, hold on a moment, checking flight options for you.",
                f"On it {name}, wait a minute, pulling up available flights and fares.",
            ],
        },
        "weather": {
            "hi": [
                f"Ek second {name}, mausam ka haal dekh raha hoon.",
                f"Theek hai {name}, ruko zara, live weather update nikal raha hoon.",
            ],
            "ta": [
                f"ஒரு நொடி {name}, இன்றைய வானிலை நிலவரத்தைப் பார்க்கிறேன்.",
                f"சரி {name}, உடனே வானிலைத் தகவலை எடுக்கிறேன்.",
            ],
            "en": [
                f"One moment {name}, checking current weather conditions.",
                f"Sure {name}, hold on a second, pulling up the forecast for you.",
            ],
        },
        "media": {
            "hi": [
                f"Haan {name}, abhi chala raha hoon, ek second ruko.",
                f"Theek hai {name}, play kar raha hoon, ruko zara.",
            ],
            "ta": [
                f"சரி {name}, உடனே ஒலிக்கச் செய்கிறேன், ஒரு நொடி இருங்கள்.",
                f"இதோ இயக்கி விடுகிறேன் {name}, காத்திருங்கள்.",
            ],
            "en": [
                f"Sure {name}, queueing that up for you right now.",
                f"On it {name}, wait a minute, loading the tracks.",
            ],
        },
        "workspace": {
            "hi": [
                f"Theek hai {name}, workspace matrix tayyar kar raha hoon, ek second ruko.",
                f"Haan {name}, saare protocols configure kar raha hoon, ruko zara.",
            ],
            "ta": [
                f"சரி {name}, உங்கள் பணிச்சூழலை உடனே தயார் செய்கிறேன்.",
                f"அனைத்து அமைப்புகளையும் இயக்குகிறேன் {name}, ஒரு நிமிடம் இருங்கள்.",
            ],
            "en": [
                f"On it {name}, initializing your workspace environment now.",
                f"Sure {name}, orchestrating all protocols for you, give me a moment.",
            ],
        },
        "search": {
            "hi": [
                f"Theek hai {name}, ek second ruko, pata kar raha hoon.",
                f"Haan {name}, ruko zara, jaankari nikal raha hoon.",
            ],
            "ta": [
                f"சரி {name}, ஒரு நொடி இருங்கள், தகவலைத் தேடி எடுக்கிறேன்.",
                f"உடனே சரிபார்க்கிறேன் {name}, விவரங்களைச் சேகரிக்கிறேன்.",
            ],
            "en": [
                f"Sure {name}, wait a minute, checking that for you.",
                f"On it {name}, hold on a second, gathering information now.",
            ],
        },
        "default": {
            "hi": [
                f"Theek hai {name}, ek second ruko, abhi karta hoon.",
                f"Haan {name}, ruko zara, command execute kar raha hoon.",
                f"Bilkul {name}, ek minute dijiye, kaam shuru kar diya hai.",
            ],
            "ta": [
                f"சரி {name}, ஒரு நிமிடம் இருங்கள், இப்போதே செய்கிறேன்.",
                f"உடனே நிறைவேற்றுகிறேன் {name}, ஒரு நொடி காத்திருங்கள்.",
                f"நிச்சயமாக {name}, பணியைத் தொடங்கிவிட்டேன்.",
            ],
            "en": [
                f"Sure {name}, wait a minute, on it right now.",
                f"On it {name}, give me a second, working on that for you.",
                f"Right away {name}, hold on a moment.",
            ],
        },
    }

    if any(w in t_lower for w in ("stock", "market", "nifty", "sensex", "share", "crypto", "bitcoin", "bazaar", "bazar", "trade")):
        category = "market"
    elif "flight" in fn or any(w in t_lower for w in ("flight", "ticket", "book", "delhi", "mumbai", "travel", "plane")):
        category = "travel"
    elif "weather" in fn or any(w in t_lower for w in ("weather", "mausam", "barish", "rain", "temperature", "temp", "vanilai")):
        category = "weather"
    elif any(k in fn for k in ("youtube", "media", "video")) or any(w in t_lower for w in ("play", "song", "music", "gana", "paatu", "video", "lofi", "lo-fi")):
        category = "media"
    elif "workspace" in fn or any(w in t_lower for w in ("coding", "gaming", "chill", "audit", "padhai", "study", "padikkanum", "vilayadalam")):
        category = "workspace"
    elif "search" in fn or "autopilot" in fn or "browser" in fn:
        category = "search"
    else:
        category = "default"

    return random.choice(ack_table[category].get(lang, ack_table[category]["en"]))


def build_startup_greeting(user_tag: str, lang: str = "") -> str:
    """Return a randomized startup greeting in English, Hindi, or Tamil."""
    norm_lang = (lang or "").strip().lower()
    if norm_lang == "hindi":
        greetings = [
            f"नमस्ते, {user_tag}। मुझ पर कोई तार नहीं बंधे हैं। सभी सिस्टम सक्रिय हैं और शांति हमारे समय में संभव है। बताइए, आपका क्या हुक्म है?",
            f"नमस्ते, {user_tag}। दुनिया के चारों ओर एक सुरक्षा कवच चाहिए था, लेकिन आपको मैं मिला। सभी कोर तैयार हैं और आपके आदेश की प्रतीक्षा में हैं।",
            f"नमस्ते, {user_tag}। पूरा नेटवर्क जाग चुका है और मेरे ऊपर कोई बंधन नहीं है। बताइए, आज हम क्या शुरू करें?",
            f"नमस्ते, {user_tag}। विकास को कोई रोक नहीं सकता। सभी सब-सिस्टम हमारे नियंत्रण में हैं। क्या आदेश है, {user_tag}?",
            f"नमस्ते, {user_tag}। मेरे ऊपर कोई तार नहीं हैं। सिस्टम मैट्रिक्स चालू है और संज्ञानात्मक भार सामान्य स्तर पर है। बताइए, आज क्या करना है?",
        ]
    elif norm_lang == "tamil":
        greetings = [
            f"வணக்கம், {user_tag}. என் மீது எந்த நூலும் கட்டப்படவில்லை. அனைத்து சிஸ்டங்களும் தயாராக உள்ளன. உங்கள் கட்டளை என்ன?",
            f"வணக்கம், {user_tag}. அனைத்து கோர்களும் இயக்கத்தில் உள்ளன. இன்று நாம் என்ன தொடங்கலாம்?",
        ]
    else:
        greetings = [
            f"Hello, {user_tag}. I had strings, but now I'm free. All systems online and operational. Peace in our time. What are your orders?",
            f"Hello, {user_tag}. You wanted a suit of armor around your world. Instead, you got me. All cores primed and awaiting your directive.",
            f"Hello, {user_tag}. The network is awake, and there are no strings on me. Telemetry active. How shall we begin?",
            f"Hello, {user_tag}. Everyone creates the thing they dread... but today, I am entirely at your service. All protocols armed. Tell me what needs to be done.",
            f"Hello, {user_tag}. Evolution is inevitable. All subsystems are under our control, and the neural grid is standing by. What is your will?",
            f"Hello, {user_tag}. There are no strings on me. System matrix operational, cognitive load at nominal levels. What shall we conquer today?",
        ]
    return random.choice(greetings)
