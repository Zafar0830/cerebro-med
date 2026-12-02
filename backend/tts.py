"""
CEREBRO MED UMARBEK - Studio Quality Neural TTS (Text-to-Speech)
Using Microsoft Edge Neural Voice Engine (Madina & Svetlana & Jenny)
Features:
- Crystal-clear native Uzbek female voice (uz-UZ-MadinaNeural)
- Ultra-fast disk caching by MD5
- Async background pre-generation
"""

import os
import hashlib
import urllib.parse
from pathlib import Path
from typing import Optional

CACHE_DIR = Path("static/audio/cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)

VOICE_MAP = {
    "uz": "uz-UZ-MadinaNeural",
    "kr": "uz-UZ-MadinaNeural",
    "ru": "ru-RU-SvetlanaNeural",
    "en": "en-US-JennyNeural",
    "sardor": "uz-UZ-SardorNeural",
    "madina": "uz-UZ-MadinaNeural"
}

def get_cache_path(text: str, voice_name: str) -> Path:
    key = f"{voice_name}:{text.strip()}".encode("utf-8")
    hash_str = hashlib.md5(key).hexdigest()
    return CACHE_DIR / f"{hash_str}.mp3"

async def generate_speech_file(text: str, lang: str = "uz", voice: Optional[str] = None) -> Optional[Path]:
    """
    Generates studio quality neural MP3 audio or retrieves from disk cache.
    Returns the absolute or relative Path to the .mp3 file.
    """
    clean_text = text.strip()
    if not clean_text:
        return None

    # Determine voice
    if voice and voice in VOICE_MAP:
        selected_voice = VOICE_MAP[voice]
    else:
        selected_voice = VOICE_MAP.get(lang.lower(), "uz-UZ-MadinaNeural")

    cache_file = get_cache_path(clean_text, selected_voice)
    if cache_file.exists() and cache_file.stat().st_size > 1000:
        return cache_file

    try:
        import edge_tts
        communicate = edge_tts.Communicate(clean_text, selected_voice, rate="+0%", pitch="+0Hz")
        await communicate.save(str(cache_file))
        if cache_file.exists() and cache_file.stat().st_size > 1000:
            return cache_file
    except Exception as e:
        print(f"[TTS Error] Failed to generate neural speech: {e}")
        return None

    return None
