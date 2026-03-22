"""Wav2Vec2-based IPA phoneme extraction with optional timestamps.

Provides two modes:
1. Free CTC decoding (extract_phonemes / _extract_token_list)
2. Reference-guided scoring (score_against_reference) — computes how well
   the audio matches each expected phoneme using CTC log-probabilities.
   This is far more reliable than free decoding for known words.
"""

import torch
import librosa
import numpy as np
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

from backend.config import WAV2VEC2_PHONEME_MODEL, SAMPLE_RATE

# Lazy-loaded module globals
_processor = None
_model = None
_device = None
_id_to_token = None
_token_to_id = None

# CTC frame parameters: wav2vec2 uses a stride of 320 samples at 16 kHz
_FRAME_STRIDE = 320
_FRAME_DURATION = _FRAME_STRIDE / SAMPLE_RATE  # 0.02 seconds


def _get_model():
    """Lazy-load the wav2vec2 phoneme model (CUDA if available, else CPU)."""
    global _processor, _model, _device, _id_to_token, _token_to_id
    if _model is None:
        _device = "cuda" if torch.cuda.is_available() else "cpu"
        _processor = Wav2Vec2Processor.from_pretrained(WAV2VEC2_PHONEME_MODEL)
        _model = Wav2Vec2ForCTC.from_pretrained(WAV2VEC2_PHONEME_MODEL).to(_device)
        _model.eval()
        # Build vocab mappings
        _token_to_id = _processor.tokenizer.get_vocab()
        _id_to_token = {v: k for k, v in _token_to_id.items()}
    return _processor, _model


def _get_blank_and_special_ids():
    """Get blank token id and special token ids."""
    proc = _processor
    blank_id = proc.tokenizer.pad_token_id
    if blank_id is None:
        blank_id = 0

    special_ids = set()
    for attr in ("bos_token", "eos_token", "unk_token", "pad_token"):
        tok = getattr(proc.tokenizer, attr, None)
        if tok and tok in _token_to_id:
            special_ids.add(_token_to_id[tok])
    if "|" in _token_to_id:
        special_ids.add(_token_to_id["|"])

    return blank_id, special_ids


# ---------------------------------------------------------------------------
# Normalization: map wav2vec2 tokens to espeak/phonemizer conventions
# ---------------------------------------------------------------------------

_TOKEN_MAP: dict[str, str] = {
    "ɾ": "ʁ",
    "r": "ʁ",
    "ɹ": "ʁ",
}


def _normalize_token(token: str) -> str:
    return _TOKEN_MAP.get(token, token)


# ---------------------------------------------------------------------------
# Phoneme-to-vocab mapping (espeak phoneme → wav2vec2 token id(s))
# ---------------------------------------------------------------------------

# Maps espeak phonemes to the wav2vec2 vocab tokens that represent them.
# Some espeak phonemes map to multiple possible wav2vec2 tokens.
_ESPEAK_TO_WAV2VEC: dict[str, list[str]] = {
    "yː": ["yː", "y"],
    "ʏ": ["y", "ʏ"],       # ʏ not in vocab, y is closest
    "øː": ["øː", "ø"],
    "œ": ["œ", "ø"],
    "ɔʏ": ["ɔɪ", "oɪ"],    # diphthong mapping
    "aɪ": ["aɪ"],
    "aʊ": ["aʊ"],
    "ʊ": ["ʊ", "u", "o"],
    "ŋ": ["ŋ", "n"],
    "ç": ["ç"],
    "x": ["x"],
    "ʁ": ["ʁ", "ɣ", "r", "ɾ", "ɹ"],
    "ə": ["ə"],
    "ɐ": ["ɐ", "ə", "a"],
}


def _phoneme_to_ids(phoneme: str) -> list[int]:
    """Map an espeak phoneme to possible wav2vec2 token IDs."""
    candidates = _ESPEAK_TO_WAV2VEC.get(phoneme)
    if candidates:
        ids = []
        for c in candidates:
            if c in _token_to_id:
                ids.append(_token_to_id[c])
        if ids:
            return ids

    # Direct lookup
    if phoneme in _token_to_id:
        return [_token_to_id[phoneme]]

    # Strip length mark and try again
    if phoneme.endswith("ː") and phoneme[:-1] in _token_to_id:
        return [_token_to_id[phoneme[:-1]]]

    return []


# ---------------------------------------------------------------------------
# Reference-guided scoring (main approach for known words)
# ---------------------------------------------------------------------------

def _get_logprobs(audio_path: str) -> np.ndarray:
    """Get frame-level log-probabilities from wav2vec2.

    Returns:
        np.ndarray of shape (num_frames, vocab_size) with log-softmax values.
    """
    processor, model = _get_model()
    speech, _ = librosa.load(audio_path, sr=SAMPLE_RATE)
    inputs = processor(speech, sampling_rate=SAMPLE_RATE, return_tensors="pt", padding=True)
    input_values = inputs.input_values.to(_device)

    with torch.no_grad():
        logits = model(input_values).logits

    log_probs = torch.log_softmax(logits, dim=-1)
    return log_probs[0].cpu().numpy()


def score_against_reference(
    audio_path: str,
    reference_phonemes: list[str],
) -> list[dict]:
    """Score how well the audio matches each reference phoneme.

    Instead of free CTC decoding (which is unreliable for German),
    this computes the maximum log-probability that each reference phoneme
    appears in the audio, and what the model actually thinks is most likely
    at that position.

    Args:
        audio_path: Path to user's audio recording.
        reference_phonemes: List of expected IPA phonemes (from phonemizer).

    Returns:
        List of dicts, one per reference phoneme:
        {
            "phoneme": str,         # expected phoneme
            "score": float,         # 0.0-1.0 confidence that it was spoken
            "best_match": str,      # what wav2vec2 thinks was spoken at that position
            "best_match_score": float,  # confidence of best_match
            "start": float,         # estimated start time
            "end": float,           # estimated end time
        }
    """
    log_probs = _get_logprobs(audio_path)
    num_frames = log_probs.shape[0]
    blank_id, special_ids = _get_blank_and_special_ids()

    results = []

    # Divide the audio into roughly equal segments per phoneme
    # (simple approach — works well for single words)
    n_phonemes = len(reference_phonemes)
    if n_phonemes == 0:
        return results

    frames_per_phoneme = max(1, num_frames // n_phonemes)

    for i, phoneme in enumerate(reference_phonemes):
        # Frame range for this phoneme
        start_frame = i * frames_per_phoneme
        end_frame = min((i + 1) * frames_per_phoneme, num_frames)
        if i == n_phonemes - 1:
            end_frame = num_frames  # last phoneme gets remaining frames

        segment = log_probs[start_frame:end_frame]  # (frames, vocab)

        # Score: max probability of any target token in this segment
        target_ids = _phoneme_to_ids(phoneme)
        if target_ids:
            # Average log-prob across frames for each target, take best
            target_scores = []
            for tid in target_ids:
                frame_probs = segment[:, tid]
                # Use mean of top-50% frames (ignores transition frames)
                sorted_probs = np.sort(frame_probs)[::-1]
                top_half = sorted_probs[:max(1, len(sorted_probs) // 2)]
                target_scores.append(float(np.mean(top_half)))
            phoneme_logprob = max(target_scores)
            # Convert to 0-1 score (log-prob of -0.5 ≈ good, -5 ≈ bad)
            phoneme_score = min(1.0, max(0.0, 1.0 + phoneme_logprob / 3.0))
        else:
            phoneme_logprob = -10.0
            phoneme_score = 0.0

        # What does the model actually think is at this position?
        # (for diagnostics)
        mean_logprobs = np.mean(segment, axis=0)
        # Exclude blank and special tokens
        for sid in special_ids | {blank_id}:
            mean_logprobs[sid] = -100.0
        best_id = int(np.argmax(mean_logprobs))
        best_token = _id_to_token.get(best_id, "?")
        best_token_score = min(1.0, max(0.0, 1.0 + float(mean_logprobs[best_id]) / 3.0))

        results.append({
            "phoneme": phoneme,
            "score": phoneme_score,
            "best_match": _normalize_token(best_token),
            "best_match_score": best_token_score,
            "start": round(start_frame * _FRAME_DURATION, 4),
            "end": round(end_frame * _FRAME_DURATION, 4),
        })

    return results


# ---------------------------------------------------------------------------
# Free CTC decoding (kept as fallback / debug)
# ---------------------------------------------------------------------------

def extract_phonemes(audio_path: str) -> str:
    """Extract IPA phoneme string from audio via free CTC decoding.

    Note: For known words, score_against_reference() is more reliable.
    """
    tokens = _extract_token_list(audio_path)
    return "".join(tokens)


def _extract_token_list(audio_path: str) -> list[str]:
    """Extract CTC-decoded token list (collapsed, no blanks, normalized)."""
    processor, model = _get_model()
    blank_id, special_ids = _get_blank_and_special_ids()

    speech, _ = librosa.load(audio_path, sr=SAMPLE_RATE)
    inputs = processor(speech, sampling_rate=SAMPLE_RATE, return_tensors="pt", padding=True)
    input_values = inputs.input_values.to(_device)

    with torch.no_grad():
        logits = model(input_values).logits

    predicted_ids = torch.argmax(logits, dim=-1)[0].cpu().numpy()

    tokens = []
    prev_id = None
    for token_id in predicted_ids:
        token_id = int(token_id)
        if token_id == prev_id:
            continue
        prev_id = token_id
        if token_id == blank_id or token_id in special_ids:
            continue
        raw_token = _id_to_token.get(token_id, "")
        if raw_token and not raw_token.startswith("<"):
            tokens.append(_normalize_token(raw_token))

    return tokens


def extract_phonemes_with_timestamps(audio_path: str) -> list[dict]:
    """Extract phonemes with start/end timestamps via CTC frame decoding.

    Returns list of {"phoneme": str, "start": float, "end": float}.
    """
    processor, model = _get_model()
    blank_id, special_ids = _get_blank_and_special_ids()

    speech, _ = librosa.load(audio_path, sr=SAMPLE_RATE)
    inputs = processor(speech, sampling_rate=SAMPLE_RATE, return_tensors="pt", padding=True)
    input_values = inputs.input_values.to(_device)

    with torch.no_grad():
        logits = model(input_values).logits

    predicted_ids = torch.argmax(logits, dim=-1)[0].cpu().numpy()

    segments = []
    prev_id = None
    segment_start_frame = 0

    for frame_idx, token_id in enumerate(predicted_ids):
        token_id = int(token_id)
        if token_id != prev_id:
            if (prev_id is not None
                    and prev_id != blank_id
                    and prev_id not in special_ids):
                raw_token = _id_to_token.get(prev_id, "")
                if raw_token and not raw_token.startswith("<"):
                    token = _normalize_token(raw_token)
                    segments.append({
                        "phoneme": token,
                        "start": round(segment_start_frame * _FRAME_DURATION, 4),
                        "end": round(frame_idx * _FRAME_DURATION, 4),
                    })
            segment_start_frame = frame_idx
            prev_id = token_id

    if (prev_id is not None
            and prev_id != blank_id
            and prev_id not in special_ids):
        raw_token = _id_to_token.get(prev_id, "")
        if raw_token and not raw_token.startswith("<"):
            token = _normalize_token(raw_token)
            segments.append({
                "phoneme": token,
                "start": round(segment_start_frame * _FRAME_DURATION, 4),
                "end": round(len(predicted_ids) * _FRAME_DURATION, 4),
            })

    return segments
