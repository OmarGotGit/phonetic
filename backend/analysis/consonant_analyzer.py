"""Consonant acoustic analysis using Parselmouth.

Detects consonant pronunciation errors that Whisper masks by always
outputting the correct German word. Currently supports:
- Fricative place of articulation via spectral center of gravity (COG)
  → catches /ç/ vs /ʃ/ confusion (the most common Egyptian Arabic error)
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isnan

import parselmouth

# Fricatives we can analyse via spectral center of gravity
_FRICATIVE_PHONEMES = {"ç", "ʃ", "x"}

# All consonants we can meaningfully analyse
_ANALYZABLE_CONSONANTS = _FRICATIVE_PHONEMES

# Minimum segment duration (seconds) for reliable spectral analysis
_MIN_CONSONANT_DURATION = 0.030

# Skip first/last 20% of segment to avoid coarticulation with adjacent sounds
_MARGIN_RATIO = 0.20

# COG reference ranges (Hz) — from acoustic phonetics literature
# These define the acceptable range for each fricative.
_COG_RANGES: dict[str, tuple[float, float]] = {
    "ç": (4000.0, 7000.0),   # palatal: high-frequency noise
    "ʃ": (2500.0, 4500.0),   # post-alveolar: mid-frequency noise
    "x": (1500.0, 3500.0),   # velar: low-frequency noise
}

# Tolerance: extend ranges by this fraction on each side
_COG_TOLERANCE = 0.15


@dataclass(frozen=True)
class ConsonantResult:
    """Result of acoustic analysis for a single consonant phoneme."""

    phoneme: str
    feature: str  # "fricative_place" | "voicing" | "aspiration"
    measurement: float  # raw acoustic value (COG in Hz, etc.)
    expected_low: float
    expected_high: float
    diagnosis: str  # "correct" | "too_retracted" | "too_fronted" etc.
    severity: float  # 0.0 = correct, 1.0 = very wrong
    likely_actual: str | None = None  # closest consonant to measured value


def analyze_consonant(
    audio_path: str,
    start_time: float,
    end_time: float,
    phoneme_ipa: str,
) -> ConsonantResult | None:
    """Analyse acoustic features of a consonant segment.

    Args:
        audio_path: Path to the full audio file.
        start_time: Start of the consonant segment in seconds.
        end_time: End of the consonant segment in seconds.
        phoneme_ipa: IPA symbol for the consonant being analysed.

    Returns:
        ConsonantResult with measurement and diagnosis,
        or None if the phoneme is not analyzable or measurements fail.
    """
    if phoneme_ipa not in _ANALYZABLE_CONSONANTS:
        return None

    if (end_time - start_time) < _MIN_CONSONANT_DURATION:
        return None

    if phoneme_ipa in _FRICATIVE_PHONEMES:
        return _analyze_fricative_place(audio_path, start_time, end_time, phoneme_ipa)

    return None


def _analyze_fricative_place(
    audio_path: str,
    start_time: float,
    end_time: float,
    phoneme_ipa: str,
) -> ConsonantResult | None:
    """Analyse fricative place of articulation via spectral center of gravity.

    /ç/ (palatal) has high COG (~5000-6000 Hz)
    /ʃ/ (post-alveolar) has lower COG (~3000-4000 Hz)
    /x/ (velar) has low COG (~2000-3000 Hz)

    Egyptian Arabic speakers commonly substitute /ʃ/ for /ç/.
    """
    cog_range = _COG_RANGES.get(phoneme_ipa)
    if cog_range is None:
        return None

    expected_low, expected_high = cog_range

    # Apply tolerance
    margin = (expected_high - expected_low) * _COG_TOLERANCE
    tol_low = expected_low - margin
    tol_high = expected_high + margin

    try:
        snd = parselmouth.Sound(audio_path)
        segment = snd.extract_part(
            from_time=start_time,
            to_time=end_time,
            preserve_times=False,
        )

        # Use middle portion to avoid coarticulation
        seg_start = segment.duration * _MARGIN_RATIO
        seg_end = segment.duration * (1.0 - _MARGIN_RATIO)
        trimmed = segment.extract_part(
            from_time=seg_start,
            to_time=seg_end,
            preserve_times=False,
        )

        # Compute spectral center of gravity
        spectrum = trimmed.to_spectrum()
        cog = spectrum.get_centre_of_gravity(power=2.0)
    except Exception:
        return None

    if cog is None or isnan(cog):
        return None

    # Diagnose
    is_ok = tol_low <= cog <= tol_high
    diagnosis, likely_actual = _diagnose_fricative(phoneme_ipa, cog, tol_low, tol_high)
    severity = _compute_severity(cog, tol_low, tol_high)

    return ConsonantResult(
        phoneme=phoneme_ipa,
        feature="fricative_place",
        measurement=round(cog, 1),
        expected_low=round(tol_low, 1),
        expected_high=round(tol_high, 1),
        diagnosis=diagnosis,
        severity=round(severity, 3),
        likely_actual=likely_actual,
    )


def _diagnose_fricative(
    phoneme: str,
    cog: float,
    tol_low: float,
    tol_high: float,
) -> tuple[str, str | None]:
    """Diagnose fricative place error and identify likely actual phoneme."""
    if tol_low <= cog <= tol_high:
        return "correct", None

    # Find which fricative the measured COG is closest to
    likely = _identify_closest_fricative(cog)
    if likely == phoneme:
        likely = None

    if cog < tol_low:
        return "too_retracted", likely  # produced further back
    return "too_fronted", likely  # produced further forward


def _identify_closest_fricative(cog: float) -> str | None:
    """Identify which fricative best matches the measured COG."""
    best_ipa = None
    best_dist = float("inf")

    for ipa, (low, high) in _COG_RANGES.items():
        mid = (low + high) / 2
        dist = abs(cog - mid)
        if dist < best_dist:
            best_dist = dist
            best_ipa = ipa

    return best_ipa


def _compute_severity(value: float, low: float, high: float) -> float:
    """Compute severity (0.0=correct, 1.0=very wrong) based on deviation."""
    if low <= value <= high:
        return 0.0
    width = high - low
    if width <= 0:
        return 1.0
    if value < low:
        return min(1.0, (low - value) / width)
    return min(1.0, (value - high) / width)
