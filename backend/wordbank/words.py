"""Built-in word bank for German pronunciation practice.

~28 words balanced across difficulty tiers (1=hardest, 2=medium, 3=easiest).
Each word targets specific phonemes from the contrastive database.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class WordEntry:
    """A single practice word."""

    german: str
    ipa: str
    difficulty: int  # 1-3
    target_phonemes: tuple[str, ...]  # IPA keys into contrastive DB
    translation: str  # German definition/context


# ---------------------------------------------------------------------------
# Word list
# ---------------------------------------------------------------------------

_WORDS: list[WordEntry] = [
    # -- Difficulty 1 (Tier 1 phonemes) ------------------------------------
    WordEntry("über", "yːbɐ", 1, ("yː",), "über etwas hinweg"),
    WordEntry("Tür", "tyːɐ̯", 1, ("yː",), "die Tür öffnen"),
    WordEntry("Übung", "yːbʊŋ", 1, ("yː",), "Übung macht den Meister"),
    WordEntry("fünf", "fʏnf", 1, ("ʏ",), "die Zahl 5"),
    WordEntry("Glück", "ɡlʏk", 1, ("ʏ",), "viel Glück!"),
    WordEntry("schön", "ʃøːn", 1, ("øː",), "schön und gut"),
    WordEntry("böse", "bøːzə", 1, ("øː", "ə"), "böse sein"),
    WordEntry("können", "kœnən", 1, ("œ", "ə"), "etwas können"),
    WordEntry("zwölf", "t͡svœlf", 1, ("œ",), "die Zahl 12"),
    WordEntry("ich", "ɪç", 1, ("ç",), "ich bin"),
    WordEntry("nicht", "nɪçt", 1, ("ç",), "nicht wahr?"),
    WordEntry("Milch", "mɪlç", 1, ("ç",), "ein Glas Milch"),
    WordEntry("Pause", "paʊzə", 1, ("p", "aʊ", "ə"), "eine Pause machen"),
    WordEntry("heute", "hɔʏtə", 1, ("ɔʏ", "ə"), "heute ist Montag"),
    WordEntry("Leute", "lɔʏtə", 1, ("ɔʏ", "ə"), "viele Leute"),

    # -- Difficulty 2 (Tier 2 phonemes) ------------------------------------
    WordEntry("Park", "paʁk", 2, ("p", "ʁ"), "im Park spazieren"),
    WordEntry("Platz", "plat͡s", 2, ("p",), "ein freier Platz"),
    WordEntry("Tag", "taːk", 2, ("tʰ",), "ein schöner Tag"),
    WordEntry("Kaffee", "kafeː", 2, ("kʰ",), "einen Kaffee trinken"),
    WordEntry("Wasser", "vasɐ", 2, ("v",), "ein Glas Wasser"),
    WordEntry("Wort", "vɔʁt", 2, ("v", "ʁ"), "ein deutsches Wort"),
    WordEntry("bitte", "bɪtə", 2, ("ə",), "bitte schön"),
    WordEntry("Name", "naːmə", 2, ("ə",), "mein Name ist..."),

    # -- Difficulty 3 (Tier 3 phonemes) ------------------------------------
    WordEntry("Buch", "buːx", 3, ("x",), "ein gutes Buch"),
    WordEntry("nach", "naːx", 3, ("x",), "nach Hause gehen"),
    WordEntry("rot", "ʁoːt", 3, ("ʁ",), "die Farbe Rot"),
    WordEntry("nein", "naɪn", 3, ("aɪ",), "ja oder nein"),
    WordEntry("Haus", "haʊs", 3, ("aʊ",), "ein großes Haus"),
]

_WORD_INDEX: dict[str, WordEntry] = {w.german.lower(): w for w in _WORDS}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_random_word(difficulty: Optional[int] = None) -> WordEntry:
    """Return a random word, optionally filtered by difficulty (1-3)."""
    pool = _WORDS if difficulty is None else [w for w in _WORDS if w.difficulty == difficulty]
    if not pool:
        pool = _WORDS
    return random.choice(pool)


def get_word(german: str) -> Optional[WordEntry]:
    """Look up a word by its German spelling (case-insensitive)."""
    return _WORD_INDEX.get(german.lower())
