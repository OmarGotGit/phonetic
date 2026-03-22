"""Contrastive phoneme database: German sounds problematic for Egyptian Arabic speakers.

Each entry documents a German phoneme that does not exist in Egyptian Arabic,
the typical substitution an Egyptian Arabic speaker would make, and an
articulatory tip in German.

References for F1/F2 ranges: Sendlmeier & Seebode (2006).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class PhonemeEntry:
    """A single problematic German phoneme for Egyptian Arabic speakers."""

    ipa: str
    german_grapheme: str
    tier: int  # 1 = hardest, 3 = easier
    typical_substitution: str
    phoneme_name: str
    articulation_tip: str
    example_words: tuple[str, ...]
    category: str  # vowel | consonant | diphthong
    f1_range: Optional[tuple[int, int]] = None  # Hz
    f2_range: Optional[tuple[int, int]] = None  # Hz
    acoustic_range: Optional[dict[str, tuple[float, float]]] = None  # e.g. {"cog": (4000, 7000)}


# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------

_DATABASE: dict[str, PhonemeEntry] = {}


def _add(entry: PhonemeEntry) -> None:
    _DATABASE[entry.ipa] = entry


# -- Tier 1: Sounds that do not exist in Arabic at all ---------------------

_add(PhonemeEntry(
    ipa="yː",
    german_grapheme="ü",
    tier=1,
    typical_substitution="iː",
    phoneme_name="Gerundeter geschlossener Vorderzungenvokal (lang)",
    articulation_tip="Sprich /iː/ wie in 'Liebe', halte die Zunge in dieser Position und runde die Lippen, als würdest du /uː/ sagen. Der entstehende Laut ist /yː/.",
    example_words=("über", "Tür", "Übung", "müde", "Frühling"),
    category="vowel",
    f1_range=(250, 330),
    f2_range=(1600, 2000),
))

_add(PhonemeEntry(
    ipa="ʏ",
    german_grapheme="ü",
    tier=1,
    typical_substitution="ɪ",
    phoneme_name="Gerundeter fast geschlossener Vorderzungenvokal (kurz)",
    articulation_tip="Wie /yː/, aber kürzer und offener. Runde die Lippen, während die Zunge in der /ɪ/-Position bleibt.",
    example_words=("fünf", "Glück", "Stück", "Brücke", "dünn"),
    category="vowel",
    f1_range=(350, 430),
    f2_range=(1500, 1900),
))

_add(PhonemeEntry(
    ipa="øː",
    german_grapheme="ö",
    tier=1,
    typical_substitution="eː",
    phoneme_name="Gerundeter halbgeschlossener Vorderzungenvokal (lang)",
    articulation_tip="Sprich /eː/ wie in 'Tee', dann runde die Lippen, ohne die Zungenposition zu ändern. Der entstehende Laut ist /øː/.",
    example_words=("schön", "böse", "Löwe", "König", "hören"),
    category="vowel",
    f1_range=(350, 430),
    f2_range=(1300, 1700),
))

_add(PhonemeEntry(
    ipa="œ",
    german_grapheme="ö",
    tier=1,
    typical_substitution="ɛ",
    phoneme_name="Gerundeter halboffener Vorderzungenvokal (kurz)",
    articulation_tip="Wie /øː/, aber kürzer und offener. Öffne den Mund etwas mehr, während die Lippen gerundet bleiben.",
    example_words=("können", "Löffel", "öffnen", "zwölf", "Wörter"),
    category="vowel",
    f1_range=(430, 530),
    f2_range=(1200, 1600),
))

_add(PhonemeEntry(
    ipa="ç",
    german_grapheme="ch",
    tier=1,
    typical_substitution="ʃ",
    phoneme_name="Stimmloser palataler Frikativ",
    articulation_tip="Setze die Zunge in die Position für /j/ (wie in 'ja') und lasse die Luft kontinuierlich strömen. Es klingt wie ein geflüstertes 'j'. Verwechsle es nicht mit 'sch' oder 'ch' wie in 'Buch'.",
    example_words=("ich", "nicht", "Milch", "Chemie", "Mädchen"),
    category="consonant",
    acoustic_range={"cog": (4000, 7000)},
))

_add(PhonemeEntry(
    ipa="p",
    german_grapheme="p/b",
    tier=1,
    typical_substitution="b",
    phoneme_name="Stimmloser bilabialer Plosiv",
    articulation_tip="Wie /b/, aber ohne Vibration der Stimmbänder. Lege die Hand an den Kehlkopf: Du solltest keine Vibration spüren, wenn du /p/ sprichst.",
    example_words=("Pause", "Papier", "Platz", "Puppe", "Prinz"),
    category="consonant",
))

_add(PhonemeEntry(
    ipa="ɔʏ",
    german_grapheme="eu/äu",
    tier=1,
    typical_substitution="oː",
    phoneme_name="Diphthong oi",
    articulation_tip="Beginne mit /ɔ/ (gerundeter halboffener Hinterzungenvokal) und gleite zu /ʏ/. Bewege die Zunge von hinten nach vorne und verenge die Lippen allmählich.",
    example_words=("heute", "Leute", "neun", "Häuser", "Freude"),
    category="diphthong",
))

# -- Tier 2: Sounds that exist in Arabic but differ systematically ---------

_add(PhonemeEntry(
    ipa="pʰ",
    german_grapheme="p",
    tier=2,
    typical_substitution="p",
    phoneme_name="Aspirierter stimmloser bilabialer Plosiv",
    articulation_tip="Sprich /p/ mit einem kräftigen Luftstoß danach. Halte ein Blatt Papier vor den Mund: Es sollte sich bei /pʰ/ bewegen.",
    example_words=("Park", "Platz", "Pasta"),
    category="consonant",
))

_add(PhonemeEntry(
    ipa="tʰ",
    german_grapheme="t",
    tier=2,
    typical_substitution="t",
    phoneme_name="Aspirierter stimmloser alveolarer Plosiv",
    articulation_tip="Sprich /t/ mit einem kräftigen Luftstoß danach. Diese Aspiration ist stärker als beim arabischen /t/.",
    example_words=("Tag", "Tisch", "Tür"),
    category="consonant",
))

_add(PhonemeEntry(
    ipa="kʰ",
    german_grapheme="k",
    tier=2,
    typical_substitution="k",
    phoneme_name="Aspirierter stimmloser velarer Plosiv",
    articulation_tip="Sprich /k/ mit einem kräftigen Luftstoß danach. Wie beim aspirierten /t/, aber mit dem hinteren Teil der Zunge.",
    example_words=("Kaffee", "Kuchen", "kalt"),
    category="consonant",
))

_add(PhonemeEntry(
    ipa="ə",
    german_grapheme="e",
    tier=2,
    typical_substitution="a",
    phoneme_name="Schwa (neutraler Vokal)",
    articulation_tip="Ein sehr kurzer, leiser Laut in unbetonten Silben. Entspanne den Mund vollständig und erzeuge einen kurzen, mühelosen Laut. Sprich ihn nicht wie ein deutliches arabisches /a/ aus.",
    example_words=("bitte", "Katze", "Name", "Liebe"),
    category="vowel",
    f1_range=(400, 500),
    f2_range=(1200, 1600),
))

_add(PhonemeEntry(
    ipa="v",
    german_grapheme="w",
    tier=2,
    typical_substitution="f",
    phoneme_name="Stimmhafter labiodentaler Frikativ",
    articulation_tip="Lege die oberen Zähne auf die Unterlippe (wie bei /f/), aber mit Vibration der Stimmbänder. Lege die Hand an den Kehlkopf, um die Vibration zu spüren.",
    example_words=("Wasser", "Wort", "wann", "Löwe"),
    category="consonant",
))

# -- Tier 3: Sounds that exist but may differ in quality -------------------

_add(PhonemeEntry(
    ipa="x",
    german_grapheme="ch",
    tier=3,
    typical_substitution="χ",
    phoneme_name="Stimmloser velarer Frikativ",
    articulation_tip="Ähnlich dem arabischen /خ/, aber leichter und an einer etwas höheren Stelle erzeugt (am Velum, nicht an der Uvula). Übertreibe die Reibung nicht.",
    example_words=("Buch", "nach", "Dach", "Koch", "acht"),
    category="consonant",
    acoustic_range={"cog": (1500, 3500)},
))

_add(PhonemeEntry(
    ipa="ʁ",
    german_grapheme="r",
    tier=3,
    typical_substitution="r",
    phoneme_name="Stimmhafter uvularer Frikativ",
    articulation_tip="Ähnlich dem arabischen /غ/, aber leichter. Entspanne den hinteren Teil der Zunge nahe der Uvula und lass die Luft mit leichter Vibration durchströmen. Benutze nicht die Zungenspitze.",
    example_words=("rot", "Regen", "sprechen", "Tür"),
    category="consonant",
))

_add(PhonemeEntry(
    ipa="aɪ",
    german_grapheme="ei/ai",
    tier=3,
    typical_substitution="eː",
    phoneme_name="Diphthong ai",
    articulation_tip="Beginne mit einem offenen /a/ und gleite zu /ɪ/. Bewege die Zunge von unten nach oben und nach vorne.",
    example_words=("nein", "Eis", "mein", "weit", "Kleid"),
    category="diphthong",
))

_add(PhonemeEntry(
    ipa="aʊ",
    german_grapheme="au",
    tier=3,
    typical_substitution="oː",
    phoneme_name="Diphthong au",
    articulation_tip="Beginne mit einem offenen /a/ und gleite zu /ʊ/. Bewege die Zunge von unten nach oben und nach hinten, während du die Lippen rundest.",
    example_words=("Haus", "Frau", "Baum", "blau", "laut"),
    category="diphthong",
))


# ---------------------------------------------------------------------------
# Standard German vowel formant ranges (Sendlmeier & Seebode 2006)
# Used for identifying which vowel the speaker actually produced.
# ---------------------------------------------------------------------------

_VOWEL_FORMANT_RANGES: dict[str, tuple[tuple[int, int], tuple[int, int]]] = {
    "iː": ((250, 330), (2000, 2400)),
    "ɪ":  ((350, 430), (1800, 2200)),
    "eː": ((350, 430), (2000, 2400)),
    "ɛ":  ((500, 600), (1600, 2000)),
    "aː": ((650, 800), (1100, 1400)),
    "a":  ((650, 800), (1100, 1400)),
    "oː": ((350, 430), (700, 1000)),
    "ɔ":  ((500, 600), (800, 1100)),
    "uː": ((250, 330), (600, 900)),
    "ʊ":  ((350, 430), (700, 1000)),
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def lookup(ipa: str) -> Optional[PhonemeEntry]:
    """Look up a phoneme by exact IPA, then by substring match."""
    # Exact match
    if ipa in _DATABASE:
        return _DATABASE[ipa]
    # Fuzzy: check if the query is a substring of a DB key or vice-versa
    for key, entry in _DATABASE.items():
        if ipa in key or key in ipa:
            return entry
    return None


def identify_closest_vowel(f1: float, f2: float) -> Optional[str]:
    """Identify which German vowel best matches the measured F1/F2 values.

    Searches both the problematic-phoneme database and the standard vowel
    ranges, returning the IPA symbol of the closest match.
    """
    # Build a combined dict of all vowel ranges
    all_ranges: dict[str, tuple[tuple[int, int], tuple[int, int]]] = {}
    for ipa, entry in _DATABASE.items():
        if entry.f1_range is not None and entry.f2_range is not None:
            all_ranges[ipa] = (entry.f1_range, entry.f2_range)
    all_ranges.update(_VOWEL_FORMANT_RANGES)

    best_ipa: Optional[str] = None
    best_dist = float("inf")

    for ipa, (f1_range, f2_range) in all_ranges.items():
        f1_mid = (f1_range[0] + f1_range[1]) / 2
        f2_mid = (f2_range[0] + f2_range[1]) / 2
        dist = ((f1 - f1_mid) ** 2 + (f2 - f2_mid) ** 2) ** 0.5
        if dist < best_dist:
            best_dist = dist
            best_ipa = ipa

    return best_ipa


def get_all_problematic_phonemes() -> list[str]:
    """Return all IPA keys in the database."""
    return list(_DATABASE.keys())
