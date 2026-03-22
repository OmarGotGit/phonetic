"""Play an audio file (MP3 or WAV) through the default output device."""

import librosa
import sounddevice as sd

from backend.config import SAMPLE_RATE


def play_audio(path: str) -> None:
    """Load an audio file with librosa and play it via sounddevice."""
    audio, sr = librosa.load(path, sr=SAMPLE_RATE, mono=True)
    sd.play(audio, samplerate=sr)
    sd.wait()
