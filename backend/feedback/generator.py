"""Generate German feedback from phoneme comparison results."""

from __future__ import annotations

from typing import Any, Optional

from backend.analysis.comparator import ComparisonResult, PhonemeError


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_ERROR_TYPE_DE = {
    "substitution": "Ersetzung",
    "deletion": "Auslassung",
    "insertion": "Einfügung",
    "quality": "Qualitätsproblem",
}

_FORMANT_DIAGNOSIS_DE = {
    "unrounded": "Die Lippen sind nicht genug gerundet — versuche, die Lippen stärker zu runden",
    "too_open": "Der Mund ist zu weit geöffnet — schließe den Mund etwas",
    "too_close": "Der Mund ist zu geschlossen — öffne den Mund etwas",
    "too_front": "Die Zunge ist zu weit vorne — bewege die Zunge etwas nach hinten",
    "too_back": "Die Zunge ist zu weit hinten — bewege die Zunge etwas nach vorne",
    "too_long": "Der Vokal wurde zu lang gesprochen — sprich ihn kürzer",
    "too_short": "Der Vokal wurde zu kurz gesprochen — halte ihn länger",
}

_CONSONANT_DIAGNOSIS_DE = {
    "too_retracted": "Der Reibelaut wird zu weit hinten gebildet — bilde den Laut weiter vorne am Gaumen",
    "too_fronted": "Der Reibelaut wird zu weit vorne gebildet — bilde den Laut weiter hinten",
}

_ENCOURAGEMENT = [
    "Sehr gut! Deine Aussprache ist ausgezeichnet! Weiter so!",
    "Gut gemacht! Es gibt noch ein paar Punkte zur Verbesserung.",
    "Nicht schlecht! Übung macht den Meister. Versuch es nochmal!",
]


def _score_emoji(score: float) -> str:
    if score >= 0.9:
        return "\U0001f7e2"  # green
    if score >= 0.7:
        return "\U0001f7e1"  # yellow
    return "\U0001f534"  # red


def _score_label(score: float) -> str:
    pct = int(round(score * 100))
    emoji = _score_emoji(score)
    return f"{emoji} Ergebnis: {pct}%"


def _encouragement(score: float) -> str:
    if score >= 0.9:
        return _ENCOURAGEMENT[0]
    if score >= 0.7:
        return _ENCOURAGEMENT[1]
    return _ENCOURAGEMENT[2]


# ---------------------------------------------------------------------------
# Error description
# ---------------------------------------------------------------------------

def _describe_error(err: PhonemeError) -> str:
    """Build a German description for a single phoneme error."""
    error_label = _ERROR_TYPE_DE.get(err.error_type, err.error_type)
    lines: list[str] = []

    if err.error_type == "quality":
        if err.predicted:
            lines.append(
                f"  \u2022 {error_label}: Du hast /{err.predicted}/ statt /{err.reference}/ gesprochen"
            )
        else:
            lines.append(
                f"  \u2022 {error_label}: Der Laut /{err.reference}/ wurde erkannt, aber die Vokalqualität stimmt nicht"
            )
    elif err.error_type == "substitution":
        lines.append(
            f"  \u2022 {error_label}: Du hast /{err.predicted}/ statt /{err.reference}/ gesprochen"
        )
    elif err.error_type == "deletion":
        lines.append(
            f"  \u2022 {error_label}: Der Laut /{err.reference}/ wurde nicht gesprochen"
        )
    elif err.error_type == "insertion":
        lines.append(
            f"  \u2022 {error_label}: Du hast den zusätzlichen Laut /{err.predicted}/ eingefügt"
        )

    if err.is_expected_substitution:
        lines.append("    Hinweis: Dies ist ein typischer Fehler für arabische Muttersprachler")

    if err.db_entry is not None:
        lines.append(f"    Tipp: {err.db_entry.articulation_tip}")
        if err.db_entry.example_words:
            examples = ", ".join(err.db_entry.example_words[:3])
            lines.append(f"    Beispiele: {examples}")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Formant diagnosis
# ---------------------------------------------------------------------------

def _describe_formant(result: Any) -> str:
    """Build German description for a formant analysis result."""
    lines: list[str] = []
    phoneme = getattr(result, "phoneme", "?")
    diagnosis = getattr(result, "diagnosis", None)
    f1 = getattr(result, "f1_measured", None)
    f2 = getattr(result, "f2_measured", None)

    duration_diag = getattr(result, "duration_diagnosis", None)

    lines.append(f"  Vokalanalyse für /{phoneme}/:")
    if f1 is not None and f2 is not None:
        lines.append(f"    F1={int(f1)} Hz, F2={int(f2)} Hz")
    if diagnosis and diagnosis in _FORMANT_DIAGNOSIS_DE:
        lines.append(f"    -> {_FORMANT_DIAGNOSIS_DE[diagnosis]}")
    elif diagnosis:
        lines.append(f"    -> {diagnosis}")
    if duration_diag and duration_diag in _FORMANT_DIAGNOSIS_DE:
        lines.append(f"    -> {_FORMANT_DIAGNOSIS_DE[duration_diag]}")

    return "\n".join(lines)


def _describe_consonant(result: Any) -> str:
    """Build German description for a consonant analysis result."""
    lines: list[str] = []
    phoneme = getattr(result, "phoneme", "?")
    diagnosis = getattr(result, "diagnosis", None)
    measurement = getattr(result, "measurement", None)
    likely = getattr(result, "likely_actual", None)

    lines.append(f"  Konsonantenanalyse für /{phoneme}/:")
    if measurement is not None:
        lines.append(f"    Schwerpunktfrequenz: {int(measurement)} Hz")
    if likely:
        lines.append(f"    -> Klingt eher wie /{likely}/")
    if diagnosis and diagnosis in _CONSONANT_DIAGNOSIS_DE:
        lines.append(f"    -> {_CONSONANT_DIAGNOSIS_DE[diagnosis]}")
    elif diagnosis and diagnosis != "correct":
        lines.append(f"    -> {diagnosis}")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main feedback generator
# ---------------------------------------------------------------------------

def generate_feedback(
    comparison: ComparisonResult,
    formant_results: Optional[list[Any]] = None,
    consonant_results: Optional[list[Any]] = None,
    word: str = "",
    recognised_word: str = "",
) -> str:
    """Generate multi-line German feedback from a comparison result.

    Args:
        comparison: The ComparisonResult from the comparator.
        formant_results: Optional list of FormantResult objects (from formant_analyzer).
        word: The German word being practiced (for display).
        recognised_word: The word Whisper actually recognised (for mismatch header).

    Returns:
        A multi-line German string ready for display.
    """
    lines: list[str] = []

    # Header
    if word:
        lines.append(f"Wort: {word}")
    lines.append(_score_label(comparison.score))
    lines.append("")

    # Word mismatch warning
    if recognised_word and word and recognised_word.lower() != word.lower():
        lines.append(
            f"Achtung: Erkannt wurde \"{recognised_word}\" statt \"{word}\"."
        )
        lines.append("")

    # IPA comparison
    lines.append(f"  Referenz:          /{comparison.reference_ipa}/")
    lines.append(f"  Deine Aussprache:  /{comparison.predicted_ipa}/")
    lines.append("")

    # Errors
    if comparison.errors:
        lines.append(f"Fehler ({len(comparison.errors)}):")
        for err in comparison.errors:
            lines.append(_describe_error(err))
        lines.append("")
    else:
        lines.append("Keine Fehler — deine Aussprache stimmt mit der Referenz überein!")
        lines.append("")

    # Formant analysis
    if formant_results:
        lines.append("Vokalqualitätsanalyse:")
        for fr in formant_results:
            lines.append(_describe_formant(fr))
        lines.append("")

    # Consonant analysis
    if consonant_results:
        lines.append("Konsonantenanalyse:")
        for cr in consonant_results:
            lines.append(_describe_consonant(cr))
        lines.append("")

    # Encouragement
    lines.append(_encouragement(comparison.score))

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Structured feedback (for API layer)
# ---------------------------------------------------------------------------

def _score_color(score: float) -> str:
    if score >= 0.9:
        return "green"
    if score >= 0.7:
        return "yellow"
    return "red"


def generate_feedback_data(
    comparison: ComparisonResult,
    formant_results: Optional[list[Any]] = None,
    consonant_results: Optional[list[Any]] = None,
    word: str = "",
    recognised_word: str = "",
) -> dict:
    """Return structured feedback as a dict (for API consumption).

    Same logic as generate_feedback() but returns machine-readable data
    instead of formatted text.
    """
    # Errors
    errors: list[dict] = []
    for err in comparison.errors:
        error_entry: dict[str, Any] = {
            "position": err.position,
            "error_type": err.error_type,
            "reference": err.reference,
            "predicted": err.predicted,
            "description": _ERROR_TYPE_DE.get(err.error_type, err.error_type),
            "is_expected": err.is_expected_substitution,
            "articulation_tip": None,
            "example_words": [],
        }

        # Build a human-readable description matching _describe_error logic
        if err.error_type == "quality":
            if err.predicted:
                error_entry["description"] = (
                    f"Du hast /{err.predicted}/ statt /{err.reference}/ gesprochen"
                )
            else:
                error_entry["description"] = (
                    f"Der Laut /{err.reference}/ wurde erkannt, "
                    "aber die Qualität stimmt nicht"
                )
        elif err.error_type == "substitution":
            error_entry["description"] = (
                f"Du hast /{err.predicted}/ statt /{err.reference}/ gesprochen"
            )
        elif err.error_type == "deletion":
            error_entry["description"] = (
                f"Der Laut /{err.reference}/ wurde nicht gesprochen"
            )
        elif err.error_type == "insertion":
            error_entry["description"] = (
                f"Du hast den zusätzlichen Laut /{err.predicted}/ eingefügt"
            )

        if err.db_entry is not None:
            error_entry["articulation_tip"] = err.db_entry.articulation_tip
            error_entry["example_words"] = list(err.db_entry.example_words[:3])

        errors.append(error_entry)

    # Formant analyses
    formant_analyses: list[dict] = []
    if formant_results:
        for fr in formant_results:
            phoneme = getattr(fr, "phoneme", "?")
            diagnosis = getattr(fr, "diagnosis", None)
            f1 = getattr(fr, "f1_measured", None)
            f2 = getattr(fr, "f2_measured", None)
            formant_analyses.append({
                "phoneme": phoneme,
                "f1_measured": float(f1) if f1 is not None else 0.0,
                "f2_measured": float(f2) if f2 is not None else 0.0,
                "diagnosis": diagnosis or "unknown",
                "diagnosis_text": _FORMANT_DIAGNOSIS_DE.get(diagnosis, diagnosis or ""),
            })

    # Consonant analyses
    consonant_analyses: list[dict] = []
    if consonant_results:
        for cr in consonant_results:
            phoneme = getattr(cr, "phoneme", "?")
            diagnosis = getattr(cr, "diagnosis", None)
            measurement = getattr(cr, "measurement", None)
            consonant_analyses.append({
                "phoneme": phoneme,
                "feature": getattr(cr, "feature", ""),
                "measurement": float(measurement) if measurement is not None else 0.0,
                "diagnosis": diagnosis or "unknown",
                "diagnosis_text": _CONSONANT_DIAGNOSIS_DE.get(diagnosis, diagnosis or ""),
            })

    return {
        "word": word,
        "recognised_word": recognised_word,
        "score": comparison.score,
        "score_color": _score_color(comparison.score),
        "reference_ipa": comparison.reference_ipa,
        "predicted_ipa": comparison.predicted_ipa,
        "errors": errors,
        "formant_analyses": formant_analyses,
        "consonant_analyses": consonant_analyses,
        "encouragement": _encouragement(comparison.score),
    }
