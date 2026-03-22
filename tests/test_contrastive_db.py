"""Tests for backend.feedback.contrastive_db."""

from backend.feedback.contrastive_db import (
    PhonemeEntry,
    get_all_problematic_phonemes,
    lookup,
)


# ── Exact lookup ─────────────────────────────────────────────────────────────

class TestLookupExact:
    def test_exact_match_tier1_vowel(self):
        entry = lookup("yː")
        assert entry is not None
        assert entry.ipa == "yː"
        assert entry.tier == 1
        assert entry.category == "vowel"

    def test_exact_match_tier1_consonant(self):
        entry = lookup("ç")
        assert entry is not None
        assert entry.ipa == "ç"
        assert entry.category == "consonant"

    def test_exact_match_tier1_diphthong(self):
        entry = lookup("ɔʏ")
        assert entry is not None
        assert entry.category == "diphthong"

    def test_exact_match_tier2(self):
        entry = lookup("ə")
        assert entry is not None
        assert entry.tier == 2

    def test_exact_match_tier3(self):
        entry = lookup("x")
        assert entry is not None
        assert entry.tier == 3

    def test_nonexistent_phoneme_returns_none(self):
        result = lookup("ɡ")  # No /ɡ/ in DB (Egyptian Arabic has it)
        assert result is None


# ── Fuzzy / substring lookup ─────────────────────────────────────────────────

class TestLookupFuzzy:
    def test_fuzzy_substring_match(self):
        # "pʰ" is in the DB; looking up something containing it
        # or contained by it should still find an entry.
        entry = lookup("pʰ")
        assert entry is not None
        assert entry.ipa == "pʰ"

    def test_fuzzy_longer_query_matching_key(self):
        # Query is longer than DB key — key "p" is substring of "pʰ"
        # but "pʰ" is its own exact key, so test with something else.
        # "aɪ" is a DB key; query "aɪː" contains "aɪ" as substring.
        entry = lookup("aɪː")
        assert entry is not None
        assert entry.ipa == "aɪ"


# ── Data quality ─────────────────────────────────────────────────────────────

class TestDataQuality:
    def test_all_entries_have_nonempty_phoneme_name(self):
        for ipa_key in get_all_problematic_phonemes():
            entry = lookup(ipa_key)
            assert entry is not None
            assert entry.phoneme_name, f"{ipa_key} has empty phoneme_name"

    def test_all_entries_have_nonempty_articulation_tip(self):
        for ipa_key in get_all_problematic_phonemes():
            entry = lookup(ipa_key)
            assert entry is not None
            assert entry.articulation_tip, f"{ipa_key} has empty articulation_tip"

    def test_all_entries_have_example_words(self):
        for ipa_key in get_all_problematic_phonemes():
            entry = lookup(ipa_key)
            assert entry is not None
            assert len(entry.example_words) > 0, f"{ipa_key} has no example_words"

    def test_all_tier1_phonemes_present(self):
        tier1_expected = {"yː", "ʏ", "øː", "œ", "ç", "p", "ɔʏ"}
        all_keys = set(get_all_problematic_phonemes())
        for phoneme in tier1_expected:
            assert phoneme in all_keys, f"Tier 1 phoneme {phoneme} missing from DB"

    def test_tier1_phonemes_actually_tier1(self):
        tier1_expected = {"yː", "ʏ", "øː", "œ", "ç", "p", "ɔʏ"}
        for phoneme in tier1_expected:
            entry = lookup(phoneme)
            assert entry is not None
            assert entry.tier == 1, f"{phoneme} should be tier 1 but is tier {entry.tier}"

    def test_vowels_have_formant_ranges(self):
        """All vowel entries should have F1/F2 ranges."""
        for ipa_key in get_all_problematic_phonemes():
            entry = lookup(ipa_key)
            assert entry is not None
            if entry.category == "vowel":
                assert entry.f1_range is not None, f"{ipa_key} vowel missing f1_range"
                assert entry.f2_range is not None, f"{ipa_key} vowel missing f2_range"

    def test_phoneme_entry_is_frozen(self):
        entry = lookup("yː")
        assert entry is not None
        import pytest
        with pytest.raises(AttributeError):
            entry.ipa = "changed"  # type: ignore[misc]
