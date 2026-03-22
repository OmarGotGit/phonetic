"""Convert German text to IPA and tokenize IPA strings into phoneme lists.

Uses the phonemizer library (espeak-ng backend) for text-to-IPA conversion.
The tokenizer handles German-specific multi-character phonemes: affricates,
diphthongs, and length marks.
"""

from __future__ import annotations

import re

from phonemizer import phonemize

from backend.config import PHONEMIZER_BACKEND, PHONEMIZER_LANGUAGE


def text_to_ipa(word: str) -> str:
    """Convert a German word to IPA using espeak-ng via phonemizer.

    Returns the IPA transcription with stress marks preserved.
    """
    result = phonemize(
        word,
        language=PHONEMIZER_LANGUAGE,
        backend=PHONEMIZER_BACKEND,
        with_stress=True,
        strip=True,
    )
    return result.strip()


# Multi-character phoneme patterns, ordered longest-first so the tokenizer
# matches greedily.  The tie-bar forms (t͡s etc.) use Unicode U+0361.
_MULTI_CHAR: list[str] = [
    # Affricates (tie-bar)
    "t͡ʃ",  # t + U+0361 + ʃ
    "t͡s",  # t + U+0361 + s
    "p͡f",  # p + U+0361 + f
    # Affricates (no tie-bar fallback)
    "tʃ",
    "ts",
    "pf",
    # Diphthongs
    "ɔʏ",
    "aɪ",
    "aʊ",
]

# Characters to strip (stress marks, syllable boundaries)
_STRIP_RE = re.compile(r"[ˈˌ.ˑ]")


def ipa_to_phoneme_list(ipa: str) -> list[str]:
    """Tokenize an IPA string into a list of phoneme tokens.

    Handles:
    - Affricates with and without tie bars (t͡s, t͡ʃ, p͡f)
    - Diphthongs (aɪ, aʊ, ɔʏ)
    - Length mark ː attaches to the preceding vowel
    - Strips stress marks (ˈ ˌ) and syllable boundaries (.)
    """
    # Strip stress marks and syllable dots
    text = _STRIP_RE.sub("", ipa).strip()

    tokens: list[str] = []
    i = 0

    while i < len(text):
        # Skip whitespace
        if text[i].isspace():
            i += 1
            continue

        # Try multi-character tokens (longest first)
        matched = False
        for mc in _MULTI_CHAR:
            if text[i:i + len(mc)] == mc:
                token = mc
                # Attach trailing length mark if present
                if i + len(mc) < len(text) and text[i + len(mc)] == "ː":
                    token += "ː"
                    i += 1
                tokens.append(token)
                i += len(mc)
                matched = True
                break

        if matched:
            continue

        # Length mark: attach to previous token
        if text[i] == "ː":
            if tokens:
                tokens[-1] = tokens[-1] + "ː"
            i += 1
            continue

        # Single character phoneme
        tokens.append(text[i])
        i += 1

    return tokens
