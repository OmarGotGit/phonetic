"""Whisper + WhisperX transcription and word-level alignment."""

from __future__ import annotations

import numpy as np
import torch
import whisper

from backend.config import WHISPER_MODEL, SAMPLE_RATE


# ---------------------------------------------------------------------------
# Phoneme duration weights for proportional time estimation
# ---------------------------------------------------------------------------

_DIPHTHONGS = {"aɪ", "aʊ", "ɔʏ"}
_PLOSIVES = {"p", "b", "t", "d", "k", "ɡ", "g"}


def phoneme_weight(phoneme: str) -> float:
    """Return a relative duration weight for a phoneme."""
    if phoneme.endswith("ː"):
        return 2.0  # long vowel
    if phoneme in _DIPHTHONGS:
        return 2.0
    if phoneme in _PLOSIVES:
        return 0.7
    # Short vowels get a slight boost over consonants
    _SHORT_VOWELS = {"a", "ɛ", "ɪ", "ɔ", "ʊ", "ʏ", "œ", "ə", "ɐ"}
    if phoneme in _SHORT_VOWELS:
        return 1.2
    return 1.0


def estimate_phoneme_times(
    phonemes: list[str],
    word_start: float,
    word_end: float,
) -> list[dict[str, object]]:
    """Estimate time windows for each phoneme using proportional weights.

    Distributes the word's time span across phonemes proportionally
    based on phoneme-type duration weights.

    Args:
        phonemes: List of IPA phoneme tokens.
        word_start: Start time of the word in seconds.
        word_end: End time of the word in seconds.

    Returns:
        List of {"phoneme": str, "start": float, "end": float}.
    """
    if not phonemes:
        return []

    weights = [phoneme_weight(p) for p in phonemes]
    total_weight = sum(weights)
    duration = word_end - word_start

    result = []
    cursor = word_start
    for phoneme, w in zip(phonemes, weights):
        seg_duration = duration * (w / total_weight)
        seg_end = cursor + seg_duration
        result.append({
            "phoneme": phoneme,
            "start": round(cursor, 4),
            "end": round(seg_end, 4),
        })
        cursor = seg_end

    return result

# Lazy-loaded module globals
_whisper_model = None
_device = None


def _get_model():
    """Lazy-load the Whisper model (CUDA if available, else CPU)."""
    global _whisper_model, _device
    if _whisper_model is None:
        _device = "cuda" if torch.cuda.is_available() else "cpu"
        _whisper_model = whisper.load_model(WHISPER_MODEL, device=_device)
    return _whisper_model


def _load_audio(audio_path: str) -> np.ndarray:
    """Load audio as float32 numpy array at 16kHz using librosa (no ffmpeg needed for WAV)."""
    import librosa
    audio, _ = librosa.load(audio_path, sr=SAMPLE_RATE, mono=True)
    return audio


def transcribe_and_align(audio_path: str, prompt: str | None = None) -> dict:
    """Transcribe audio and produce word-level timestamps.

    Args:
        audio_path: Path to audio file.
        prompt: Optional initial prompt to guide Whisper (e.g. the target word).
                Reduces hallucination on short single-word recordings.

    Returns:
        dict with keys:
            text: Full transcribed text.
            language: Detected/forced language code.
            word_segments: list of {"word": str, "start": float, "end": float}.
    """
    import librosa

    model = _get_model()

    # Load audio via librosa (works for WAV without ffmpeg)
    audio = _load_audio(audio_path)

    # Transcribe with Whisper (force German), pass numpy array directly
    with torch.no_grad():
        # Whisper expects float32 numpy array at 16kHz
        kwargs: dict = {"language": "de", "fp16": False}
        if prompt:
            kwargs["initial_prompt"] = prompt
        result = model.transcribe(audio, **kwargs)

    text = result.get("text", "").strip()
    language = result.get("language", "de")

    # Attempt WhisperX word-level alignment
    word_segments = []
    try:
        import whisperx

        align_model, align_metadata = whisperx.load_align_model(
            language_code=language, device=_device
        )
        aligned = whisperx.align(
            result["segments"],
            align_model,
            align_metadata,
            audio,  # pass numpy array instead of file path
            _device,
        )
        for seg in aligned.get("word_segments", []):
            word_segments.append({
                "word": seg["word"],
                "start": seg["start"],
                "end": seg["end"],
            })
    except Exception:
        # Fallback: WhisperX often fails on single-word utterances
        pass

    if not word_segments and text:
        # Fallback to full audio duration
        duration = librosa.get_duration(y=audio, sr=SAMPLE_RATE)
        word_segments = [{"word": text, "start": 0.0, "end": duration}]

    return {
        "text": text,
        "language": language,
        "word_segments": word_segments,
    }
