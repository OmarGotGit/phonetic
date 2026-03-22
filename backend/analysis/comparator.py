"""Core phoneme comparison engine.

Implements weighted edit-distance alignment between reference and predicted
IPA transcriptions, with a similarity matrix tuned for Egyptian Arabic
speaker error patterns.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from backend.analysis.reference_ipa import ipa_to_phoneme_list
from backend.feedback.contrastive_db import PhonemeEntry, lookup


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PhonemeError:
    """A single phoneme-level error found during alignment."""

    position: int
    reference: Optional[str]
    predicted: Optional[str]
    error_type: str  # "substitution" | "deletion" | "insertion"
    db_entry: Optional[PhonemeEntry]
    is_expected_substitution: bool


@dataclass(frozen=True)
class ComparisonResult:
    """Full result of comparing reference vs predicted IPA."""

    reference_ipa: str
    predicted_ipa: str
    alignment: list[tuple[Optional[str], Optional[str]]]
    errors: list[PhonemeError]
    score: float  # 0.0 – 1.0
    phoneme_scores: list[float] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Similarity matrix
# ---------------------------------------------------------------------------

# Maps (phoneme_a, phoneme_b) -> substitution cost (0.0 = identical, 1.0 = unrelated).
# The matrix is symmetric; we store both directions.
_SIMILAR_PAIRS_RAW: dict[tuple[str, str], float] = {
    # Rounded ↔ unrounded vowel pairs
    ("yː", "iː"): 0.3,
    ("ʏ", "ɪ"): 0.3,
    ("øː", "eː"): 0.3,
    ("œ", "ɛ"): 0.3,
    # Length only (long ↔ short of same vowel quality)
    ("yː", "ʏ"): 0.2,
    ("yː", "y"): 0.1,
    ("iː", "ɪ"): 0.2,
    ("iː", "i"): 0.1,
    ("eː", "ɛ"): 0.2,
    ("eː", "e"): 0.1,
    ("oː", "ɔ"): 0.2,
    ("oː", "o"): 0.1,
    ("uː", "ʊ"): 0.2,
    ("uː", "u"): 0.1,
    ("øː", "œ"): 0.2,
    ("øː", "ø"): 0.1,
    ("aː", "a"): 0.2,
    # Short ↔ wav2vec2 bare variants (no length mark)
    ("ʏ", "y"): 0.15,
    ("ɪ", "i"): 0.15,
    ("ɛ", "e"): 0.15,
    ("ɔ", "o"): 0.15,
    ("ʊ", "u"): 0.15,
    ("œ", "ø"): 0.15,
    # Close vowel confusions (common in wav2vec2 output)
    ("ʊ", "o"): 0.2,
    ("ɔ", "o"): 0.15,
    ("u", "o"): 0.2,
    ("ʊ", "u"): 0.15,
    # Voicing pairs
    ("p", "b"): 0.3,
    ("t", "d"): 0.3,
    ("k", "ɡ"): 0.3,
    ("s", "z"): 0.3,
    ("f", "v"): 0.3,
    ("ʃ", "ʒ"): 0.3,
    # Fricative confusion
    ("ç", "ʃ"): 0.4,
    ("ç", "x"): 0.4,
    ("x", "χ"): 0.2,
    ("v", "f"): 0.3,
    ("v", "w"): 0.3,
    # R variants
    ("ʁ", "r"): 0.3,
    ("ʁ", "ɣ"): 0.3,
    # Schwa vs open vowels
    ("ə", "a"): 0.4,
    ("ə", "ɛ"): 0.4,
    ("ə", "e"): 0.3,
    # Diphthong confusions
    ("aɪ", "eː"): 0.4,
    ("aʊ", "oː"): 0.4,
    ("ɔʏ", "oː"): 0.5,
    ("ɔʏ", "ɔ"): 0.4,
    # Nasal confusions (common in wav2vec2)
    ("n", "ŋ"): 0.3,
    ("m", "n"): 0.4,
    ("m", "ŋ"): 0.3,
    ("ŋ", "m"): 0.3,
}

# Build symmetric lookup
_SIMILAR_PAIRS: dict[tuple[str, str], float] = {}
for (a, b), cost in _SIMILAR_PAIRS_RAW.items():
    _SIMILAR_PAIRS[(a, b)] = cost
    _SIMILAR_PAIRS[(b, a)] = cost


# ---------------------------------------------------------------------------
# Alignment (weighted edit distance via dynamic programming)
# ---------------------------------------------------------------------------

_INSERTION_COST = 0.8
_DELETION_COST = 0.9
_DEFAULT_SUB_COST = 1.0


def _sub_cost(a: str, b: str) -> float:
    """Substitution cost between two phonemes."""
    if a == b:
        return 0.0
    return _SIMILAR_PAIRS.get((a, b), _DEFAULT_SUB_COST)


def _align_phonemes(
    ref: list[str], pred: list[str]
) -> list[tuple[Optional[str], Optional[str]]]:
    """Align two phoneme lists using weighted edit distance (DP).

    Returns a list of (ref_phoneme | None, pred_phoneme | None) pairs.
    None on the left = insertion; None on the right = deletion.
    """
    n, m = len(ref), len(pred)

    # DP table
    dp = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        dp[i][0] = dp[i - 1][0] + _DELETION_COST
    for j in range(1, m + 1):
        dp[0][j] = dp[0][j - 1] + _INSERTION_COST

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sub = dp[i - 1][j - 1] + _sub_cost(ref[i - 1], pred[j - 1])
            delete = dp[i - 1][j] + _DELETION_COST
            insert = dp[i][j - 1] + _INSERTION_COST
            dp[i][j] = min(sub, delete, insert)

    # Backtrace
    alignment: list[tuple[Optional[str], Optional[str]]] = []
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0:
            sub = dp[i - 1][j - 1] + _sub_cost(ref[i - 1], pred[j - 1])
            if abs(dp[i][j] - sub) < 1e-9:
                alignment.append((ref[i - 1], pred[j - 1]))
                i -= 1
                j -= 1
                continue
        if i > 0:
            delete = dp[i - 1][j] + _DELETION_COST
            if abs(dp[i][j] - delete) < 1e-9:
                alignment.append((ref[i - 1], None))
                i -= 1
                continue
        if j > 0:
            alignment.append((None, pred[j - 1]))
            j -= 1

    alignment.reverse()
    return alignment


# ---------------------------------------------------------------------------
# Expected substitution check
# ---------------------------------------------------------------------------

def _is_expected(ref_phoneme: str, pred_phoneme: str) -> bool:
    """Check if a substitution matches a known Egyptian Arabic error pattern."""
    entry = lookup(ref_phoneme)
    if entry is None:
        return False
    return entry.typical_substitution == pred_phoneme


# ---------------------------------------------------------------------------
# Main compare function
# ---------------------------------------------------------------------------

def compare(
    reference_ipa: str,
    predicted_ipa: str | list[str],
) -> ComparisonResult:
    """Compare reference and predicted IPA transcriptions.

    Tokenizes both inputs, aligns them via weighted edit distance,
    classifies errors, and computes a score.

    Args:
        reference_ipa: Reference IPA string (from phonemizer).
        predicted_ipa: Either a continuous IPA string or a pre-tokenized
            list of phoneme tokens (from wav2vec2 CTC decoding).

    Returns a ComparisonResult with alignment details and per-phoneme scores.
    """
    ref_tokens = ipa_to_phoneme_list(reference_ipa)
    if isinstance(predicted_ipa, list):
        pred_tokens = predicted_ipa
        predicted_ipa_str = "".join(predicted_ipa)
    else:
        pred_tokens = ipa_to_phoneme_list(predicted_ipa)
        predicted_ipa_str = predicted_ipa

    alignment = _align_phonemes(ref_tokens, pred_tokens)

    errors: list[PhonemeError] = []
    phoneme_scores: list[float] = []

    for pos, (ref_ph, pred_ph) in enumerate(alignment):
        if ref_ph is not None and pred_ph is not None:
            # Match or substitution
            cost = _sub_cost(ref_ph, pred_ph)
            phoneme_scores.append(1.0 - cost)
            if cost > 0.0:
                db_entry = lookup(ref_ph)
                expected = _is_expected(ref_ph, pred_ph)
                errors.append(PhonemeError(
                    position=pos,
                    reference=ref_ph,
                    predicted=pred_ph,
                    error_type="substitution",
                    db_entry=db_entry,
                    is_expected_substitution=expected,
                ))
        elif ref_ph is not None and pred_ph is None:
            # Deletion
            phoneme_scores.append(1.0 - _DELETION_COST)
            db_entry = lookup(ref_ph)
            errors.append(PhonemeError(
                position=pos,
                reference=ref_ph,
                predicted=None,
                error_type="deletion",
                db_entry=db_entry,
                is_expected_substitution=False,
            ))
        elif ref_ph is None and pred_ph is not None:
            # Insertion
            phoneme_scores.append(1.0 - _INSERTION_COST)
            errors.append(PhonemeError(
                position=pos,
                reference=None,
                predicted=pred_ph,
                error_type="insertion",
                db_entry=None,
                is_expected_substitution=False,
            ))

    # Overall score: mean of per-phoneme scores, clamped to [0, 1]
    if phoneme_scores:
        raw_score = sum(phoneme_scores) / len(phoneme_scores)
        score = max(0.0, min(1.0, raw_score))
    else:
        score = 1.0  # Both empty = perfect match

    return ComparisonResult(
        reference_ipa=reference_ipa,
        predicted_ipa=predicted_ipa_str if isinstance(predicted_ipa, list) else predicted_ipa,
        alignment=alignment,
        errors=errors,
        score=score,
        phoneme_scores=phoneme_scores,
    )
