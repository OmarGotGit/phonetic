"""Generate reference pronunciation audio using edge-tts."""

import asyncio
from pathlib import Path

import edge_tts

from backend.config import TEMP_DIR, TTS_RATE, TTS_VOICE


async def _generate(word: str) -> str:
    """Async helper that calls edge-tts and saves MP3 to TEMP_DIR."""
    TEMP_DIR.mkdir(exist_ok=True)
    output_path = TEMP_DIR / f"ref_{word}.mp3"
    communicate = edge_tts.Communicate(word, TTS_VOICE, rate=TTS_RATE)
    await communicate.save(str(output_path))
    return str(output_path)


def generate_reference_audio(word: str) -> str:
    """Generate reference audio for *word* via edge-tts.

    Returns the file path of the saved MP3.
    """
    return asyncio.run(_generate(word))
