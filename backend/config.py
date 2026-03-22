"""Shared constants for the Phonetic app."""

import os
import tempfile
from pathlib import Path

# espeak-ng library path (required by phonemizer on Windows)
_ESPEAK_LIB = r"C:\Program Files\eSpeak NG\libespeak-ng.dll"
if os.path.exists(_ESPEAK_LIB):
    os.environ.setdefault("PHONEMIZER_ESPEAK_LIBRARY", _ESPEAK_LIB)

# Audio settings
SAMPLE_RATE = 16000
CHANNELS = 1
MAX_RECORDING_SECONDS = 5
SILENCE_THRESHOLD = 0.01
SILENCE_DURATION = 1.5

# ML model identifiers
WHISPER_MODEL = "medium"
WAV2VEC2_PHONEME_MODEL = "facebook/wav2vec2-lv-60-espeak-cv-ft"

# TTS settings
TTS_VOICE = "de-DE-ConradNeural"
TTS_RATE = "-20%"

# Phonemizer settings
PHONEMIZER_LANGUAGE = "de"
PHONEMIZER_BACKEND = "espeak"

# Temp directory for audio files
TEMP_DIR = Path(tempfile.gettempdir()) / "phonetic"
TEMP_DIR.mkdir(exist_ok=True)
