"""Formant analysis for vowel quality assessment using Parselmouth."""

from dataclasses import dataclass
from math import isnan
from statistics import median

import parselmouth

# Rounded front vowels that Egyptian Arabic speakers commonly unround
_ROUNDED_VOWELS = {"yː", "ʏ", "øː", "œ"}

# All vowels we can meaningfully analyse formants for
_VOWEL_PHONEMES = {
    "iː", "ɪ", "yː", "ʏ", "eː", "ɛ", "øː", "œ",
    "aː", "a", "ɑː", "oː", "ɔ", "uː", "ʊ", "əː", "ə",
}

# Tolerance: extend expected ranges by this fraction of range width on each side
_RANGE_TOLERANCE = 0.15

# Minimum vowel segment duration (seconds) for reliable formant extraction
_MIN_VOWEL_DURATION = 0.040

# Multi-point sampling parameters
_N_SAMPLES = 7
_MARGIN_RATIO = 0.20  # skip first/last 20% of segment to avoid coarticulation

# Sendlmeier & Seebode reference data is primarily from male speakers (~130 Hz F0)
_REFERENCE_F0 = 130.0


@dataclass(frozen=True)
class FormantResult:
    """Result of formant analysis for a single vowel phoneme."""
    phoneme: str
    f1_measured: float
    f2_measured: float
    f1_expected: float
    f2_expected: float
    f1_ok: bool
    f2_ok: bool
    diagnosis: str
    severity: float = 0.0  # 0.0 = correct, 1.0 = very wrong
    likely_actual: str | None = None  # closest vowel to measured formants
    duration_diagnosis: str | None = None  # "too_long" | "too_short" | None
    duration_ratio: float = 0.0  # actual_duration / expected_duration


def analyze_vowel_formants(
    audio_path: str,
    start_time: float,
    end_time: float,
    phoneme_ipa: str,
    word_duration: float = 0.0,
    expected_weight_ratio: float = 0.0,
) -> FormantResult | None:
    """Analyse F1/F2 formants for a vowel segment and diagnose quality.

    Args:
        audio_path: Path to the full audio file.
        start_time: Start of the vowel segment in seconds.
        end_time: End of the vowel segment in seconds.
        phoneme_ipa: IPA symbol for the vowel being analysed.
        word_duration: Total word duration in seconds (for length check).
        expected_weight_ratio: Expected fraction of word duration for this phoneme.

    Returns:
        FormantResult with measured/expected formants and diagnosis,
        or None if the phoneme is not a vowel or measurements fail.
    """
    # Only analyse vowels
    if phoneme_ipa not in _VOWEL_PHONEMES:
        return None

    # Minimum duration guard
    if (end_time - start_time) < _MIN_VOWEL_DURATION:
        return None

    # Look up expected formant ranges from contrastive DB
    try:
        from backend.feedback.contrastive_db import lookup
    except ImportError:
        return None

    db_entry = lookup(phoneme_ipa)
    if db_entry is None or db_entry.f1_range is None or db_entry.f2_range is None:
        return None

    f1_expected_low, f1_expected_high = db_entry.f1_range
    f2_expected_low, f2_expected_high = db_entry.f2_range

    # Apply tolerance margins to widen acceptable ranges
    f1_margin = (f1_expected_high - f1_expected_low) * _RANGE_TOLERANCE
    f2_margin = (f2_expected_high - f2_expected_low) * _RANGE_TOLERANCE
    f1_tol_low = f1_expected_low - f1_margin
    f1_tol_high = f1_expected_high + f1_margin
    f2_tol_low = f2_expected_low - f2_margin
    f2_tol_high = f2_expected_high + f2_margin

    # Midpoints as reference values
    f1_expected = (f1_expected_low + f1_expected_high) / 2
    f2_expected = (f2_expected_low + f2_expected_high) / 2

    # Extract audio segment and measure formants with Parselmouth
    try:
        snd = parselmouth.Sound(audio_path)
        segment = snd.extract_part(
            from_time=start_time,
            to_time=end_time,
            preserve_times=False,
        )

        # Estimate F0 to select appropriate Burg max_formant
        max_formant = _estimate_max_formant(segment)
        formant = segment.to_formant_burg(
            maximum_formant=max_formant,
            max_number_of_formants=5.0,
        )

        # Multi-point sampling in the middle 60% of the segment
        seg_start = segment.duration * _MARGIN_RATIO
        seg_end = segment.duration * (1.0 - _MARGIN_RATIO)
        if _N_SAMPLES > 1:
            step = (seg_end - seg_start) / (_N_SAMPLES - 1)
            sample_times = [seg_start + i * step for i in range(_N_SAMPLES)]
        else:
            sample_times = [segment.duration / 2]

        f1_samples, f2_samples = [], []
        for t in sample_times:
            f1 = formant.get_value_at_time(1, t)
            f2 = formant.get_value_at_time(2, t)
            if (f1 is not None and not isnan(f1)
                    and f2 is not None and not isnan(f2)):
                f1_samples.append(f1)
                f2_samples.append(f2)

        if len(f1_samples) < 3:
            return None

        f1_measured = median(f1_samples)
        f2_measured = median(f2_samples)

        # F0-based formant scaling: normalize to reference speaker
        speaker_f0 = _estimate_median_f0(segment)
        f1_measured, f2_measured = _normalize_formants(
            f1_measured, f2_measured, speaker_f0,
        )
    except Exception:
        return None

    # Determine if measured values fall within tolerant ranges
    f1_ok = f1_tol_low <= f1_measured <= f1_tol_high
    f2_ok = f2_tol_low <= f2_measured <= f2_tol_high

    # Diagnosis
    diagnosis = _diagnose(phoneme_ipa, f1_measured, f2_measured,
                          f1_expected, f2_expected, f1_ok, f2_ok)

    # Severity: how far outside the tolerant range (normalized by range width)
    severity = _compute_severity(
        f1_measured, f2_measured,
        f1_tol_low, f1_tol_high,
        f2_tol_low, f2_tol_high,
    )

    # Identify what vowel the speaker likely produced (when incorrect)
    likely_actual = None
    if diagnosis != "correct":
        from backend.feedback.contrastive_db import identify_closest_vowel
        likely_actual = identify_closest_vowel(f1_measured, f2_measured)
        # Don't report if it matched the expected phoneme
        if likely_actual == phoneme_ipa:
            likely_actual = None

    # Duration check: detect over-lengthened short vowels / truncated long vowels
    duration_diagnosis = None
    duration_ratio = 0.0
    if word_duration > 0 and expected_weight_ratio > 0:
        actual_duration = end_time - start_time
        expected_duration = word_duration * expected_weight_ratio
        if expected_duration > 0:
            duration_ratio = actual_duration / expected_duration
            # Short vowel held too long (e.g. "biiite" instead of "bitte")
            if duration_ratio > 1.8:
                duration_diagnosis = "too_long"
            # Long vowel cut too short
            elif duration_ratio < 0.5:
                duration_diagnosis = "too_short"

    return FormantResult(
        phoneme=phoneme_ipa,
        f1_measured=round(f1_measured, 1),
        f2_measured=round(f2_measured, 1),
        f1_expected=round(f1_expected, 1),
        f2_expected=round(f2_expected, 1),
        f1_ok=f1_ok,
        f2_ok=f2_ok,
        diagnosis=diagnosis,
        severity=round(severity, 3),
        likely_actual=likely_actual,
        duration_diagnosis=duration_diagnosis,
        duration_ratio=round(duration_ratio, 2),
    )


def _estimate_median_f0(segment: parselmouth.Sound) -> float:
    """Estimate median fundamental frequency (F0) of a sound segment."""
    pitch = segment.to_pitch()
    f0_values = [f for f in pitch.selected_array["frequency"] if f > 0]
    if f0_values:
        return median(f0_values)
    return 150.0  # fallback: assume mid-range speaker


def _estimate_max_formant(segment: parselmouth.Sound) -> float:
    """Select max_formant for Burg algorithm based on estimated speaker F0.

    Default Parselmouth max_formant (5500 Hz) is tuned for female speakers.
    Male speakers need ~5000 Hz; using the wrong value shifts all formants.
    """
    f0 = _estimate_median_f0(segment)
    if f0 < 165:
        return 5000.0   # likely male
    if f0 > 200:
        return 5500.0   # likely female
    return 5200.0        # ambiguous


def _normalize_formants(
    f1: float, f2: float, speaker_f0: float,
) -> tuple[float, float]:
    """Scale formants based on speaker F0 relative to reference population.

    Sendlmeier & Seebode data was primarily from male speakers (F0 ~130 Hz).
    Higher F0 speakers have systematically higher formants; this scaling
    partially corrects for that.
    """
    if speaker_f0 <= 0:
        return f1, f2
    scale = _REFERENCE_F0 / speaker_f0
    # Only apply partial scaling (0.6 blend) to avoid over-correction
    blend = 0.6
    effective_scale = 1.0 + blend * (scale - 1.0)
    return f1 * effective_scale, f2 * effective_scale


def _compute_severity(
    f1: float,
    f2: float,
    f1_low: float,
    f1_high: float,
    f2_low: float,
    f2_high: float,
) -> float:
    """Compute severity (0.0=correct, 1.0=very wrong) based on formant deviation.

    Measures how far outside the expected range each formant falls,
    normalized by the range width, then returns the max deviation.
    """
    def _deviation(value: float, low: float, high: float) -> float:
        if low <= value <= high:
            return 0.0
        width = high - low
        if width <= 0:
            return 1.0
        if value < low:
            return min(1.0, (low - value) / width)
        return min(1.0, (value - high) / width)

    f1_dev = _deviation(f1, f1_low, f1_high)
    f2_dev = _deviation(f2, f2_low, f2_high)
    return max(f1_dev, f2_dev)


def _diagnose(
    phoneme: str,
    f1: float,
    f2: float,
    f1_exp: float,
    f2_exp: float,
    f1_ok: bool,
    f2_ok: bool,
) -> str:
    """Produce a human-readable diagnosis string.

    For rounded vowels (yː, ʏ, øː, œ): if F2 is too high, the most
    likely cause is unrounding — the most common error for Egyptian
    Arabic speakers who lack these vowels natively.

    For other vowels the diagnosis is directional:
        F1 too high → too_open, F1 too low → too_close
        F2 too high → too_front, F2 too low → too_back
    """
    if f1_ok and f2_ok:
        return "correct"

    # Rounded-vowel special case: F2 too high → unrounded
    if phoneme in _ROUNDED_VOWELS and not f2_ok and f2 > f2_exp:
        return "unrounded"

    # General directional diagnosis
    parts = []
    if not f1_ok:
        parts.append("too_open" if f1 > f1_exp else "too_close")
    if not f2_ok:
        parts.append("too_front" if f2 > f2_exp else "too_back")

    return ", ".join(parts) if parts else "correct"
