"""Pure-Python text cleaning, language detection, and neural voice routing."""
from __future__ import annotations

import re

_HINGLISH_MARKERS = frozenset({
    "haan", "nahi", "nahin", "kya", "kaise", "kaisa", "kaisi", "karenge",
    "karna", "karo", "kijiye", "kariye", "theek", "thik", "accha", "achha",
    "bataiye", "batao", "hum", "aap", "mera", "meri", "mere", "aapka", "aapki",
    "namaste", "namaskar", "shukriya", "dhanyawad", "alvida", "kholo", "chalu",
    "band", "roko", "aaj", "kal", "abhi", "zaroor", "bolo", "boliye", "kripya",
    "sunao", "suno", "madad", "chahiye", "raha", "rahe", "rahi", "hoga", "hogi",
})

_TANGLISH_MARKERS = frozenset({
    "vanakkam", "nandri", "enna", "eppadi", "epdi", "irukinga", "irukkeenga",
    "irukku", "iruku", "sollu", "sollunga", "pannu", "pannunga", "seiyunga",
    "kaattu", "kaattunga", "konjam", "nalla", "seri", "sari", "aama", "aamaa",
    "illa", "illai", "ponga", "vaa", "vaanga", "paaru", "paarunga", "edhu",
    "enge", "enga", "eppo", "yaar", "ethuku", "theriyum", "theriyala",
    "pudikkum", "venum", "vendaam", "kidaikkuma", "mudiyuma", "inniki",
    "innaiku", "naalaiku", "namma", "naan", "neenga", "unga", "ennoda",
    "unnoda", "pesu", "pesunga", "kelu", "kelunga", "thaan", "solla",
})


def clean_tts_text(text: str) -> str:
    """Strip markdown formatting, code snippets, URLs, emojis, and noisy symbols before synthesis."""
    if not text:
        return ""
    text = re.sub(r"```[\s\S]*?```", "", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)
    text = re.sub(r"https?://\S+", "", text)
    text = re.sub(r"[*_~#>|]", "", text)
    text = re.sub(r"[\u2022\u25cf\u25cb\u25aa\u25ab\u25b6\u25c0]", " ", text)
    text = re.sub(r"[\U00010000-\U0010ffff]", "", text)
    text = re.sub(r"[\u2600-\u27bf]", "", text)
    text = re.sub(r"[\ufe00-\ufe0f]", "", text)
    text = re.sub(r"^(?:ultron|jarvis|assistant|system)\s*:\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"^[\"\'“”‘’`:—\-\s\.\,\;]+", "", text)
    text = re.sub(r"[\"\'“”‘’`\s]+$", "", text)
    return re.sub(r"\s+", " ", text).strip()


def split_speech_chunks(text: str, max_chars: int = 180) -> list[str]:
    """Break text into natural, sentence-aligned chunks for fast, zero-timeout synthesis."""
    if len(text) <= max_chars:
        return [text]
    raw_parts = re.split(r"(?<=[.!?])\s+", text)
    chunks: list[str] = []
    curr = ""
    for part in raw_parts:
        part = part.strip()
        if not part:
            continue
        if len(curr) + len(part) + 1 <= max_chars:
            curr = f"{curr} {part}".strip() if curr else part
        else:
            if curr:
                chunks.append(curr)
            curr = part
    if curr:
        chunks.append(curr)
    return chunks


def is_tamil_content(text: str) -> bool:
    """Detects Tamil script (U+0B80..U+0BFF) or conversational Tamil / Tanglish phrasing."""
    if not text:
        return False
    if re.search(r"[\u0B80-\u0BFF]", text):
        return True
    words = set(re.findall(r"\b[a-zA-Z]+\b", text.lower()))
    return len(words.intersection(_TANGLISH_MARKERS)) >= 2


def is_hindi_content(text: str) -> bool:
    """Detects Devanagari script or conversational Hindi / Hinglish phrasing."""
    if not text:
        return False
    if re.search(r"[\u0900-\u097F]", text):
        return True
    words = set(re.findall(r"\b[a-zA-Z]+\b", text.lower()))
    return len(words.intersection(_HINGLISH_MARKERS)) >= 2


def detect_speech_language(text: str) -> str:
    """Return 'ta' for Tamil/Tanglish, 'hi' for Hindi/Hinglish, or 'en' otherwise."""
    if not text:
        return "en"
    if re.search(r"[\u0B80-\u0BFF]", text):
        return "ta"
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    words = set(re.findall(r"\b[a-zA-Z]+\b", text.lower()))
    ta_hits = len(words.intersection(_TANGLISH_MARKERS))
    hi_hits = len(words.intersection(_HINGLISH_MARKERS))
    if ta_hits >= 2 and ta_hits >= hi_hits:
        return "ta"
    if hi_hits >= 2:
        return "hi"
    return "en"


def _is_female_voice(voice_name: str) -> bool:
    v_lower = (voice_name or "").lower()
    return any(f in v_lower for f in (
        "aria", "jenny", "swara", "pallavi", "female", "kore", "aoede", "friday", "nova"
    ))


def resolve_voice_for_text(text: str, default_voice: str) -> str:
    """Dynamically routes text to an appropriate high-fidelity neural voice."""
    lang = detect_speech_language(text)
    is_female = _is_female_voice(default_voice)
    if lang == "ta":
        return "ta-IN-PallaviNeural" if is_female else "ta-IN-ValluvarNeural"
    if lang == "hi":
        return "hi-IN-SwaraNeural" if is_female else "hi-IN-MadhurNeural"
    return default_voice
