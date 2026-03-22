"""Tests for backend.analysis.reference_ipa — ipa_to_phoneme_list only.

text_to_ipa is NOT tested here because it requires espeak-ng to be installed.
"""

from backend.analysis.reference_ipa import ipa_to_phoneme_list


class TestDiphthongs:
    def test_aI_diphthong(self):
        tokens = ipa_to_phoneme_list("naɪn")
        assert "aɪ" in tokens
        assert tokens == ["n", "aɪ", "n"]

    def test_aU_diphthong(self):
        tokens = ipa_to_phoneme_list("haʊs")
        assert "aʊ" in tokens
        assert tokens == ["h", "aʊ", "s"]

    def test_OY_diphthong(self):
        tokens = ipa_to_phoneme_list("hɔʏtə")
        assert "ɔʏ" in tokens
        assert tokens == ["h", "ɔʏ", "t", "ə"]


class TestAffricates:
    def test_ts_affricate_with_tie_bar(self):
        tokens = ipa_to_phoneme_list("t͡svœlf")
        assert "t͡s" in tokens
        assert tokens == ["t͡s", "v", "œ", "l", "f"]

    def test_tsh_affricate_with_tie_bar(self):
        tokens = ipa_to_phoneme_list("t͡ʃ")
        assert tokens == ["t͡ʃ"]

    def test_pf_affricate_with_tie_bar(self):
        tokens = ipa_to_phoneme_list("p͡f")
        assert tokens == ["p͡f"]

    def test_ts_affricate_without_tie_bar(self):
        tokens = ipa_to_phoneme_list("tsvœlf")
        assert "ts" in tokens

    def test_pf_affricate_without_tie_bar(self):
        tokens = ipa_to_phoneme_list("pfant")
        assert "pf" in tokens


class TestLengthMarks:
    def test_long_vowel(self):
        tokens = ipa_to_phoneme_list("ʃøːn")
        assert "øː" in tokens
        assert tokens == ["ʃ", "øː", "n"]

    def test_long_y(self):
        tokens = ipa_to_phoneme_list("yːbɐ")
        assert "yː" in tokens
        assert tokens == ["yː", "b", "ɐ"]

    def test_multiple_long_vowels(self):
        tokens = ipa_to_phoneme_list("iːeː")
        assert tokens == ["iː", "eː"]


class TestStressMarks:
    def test_primary_stress_stripped(self):
        tokens = ipa_to_phoneme_list("ˈʃøːn")
        assert "ˈ" not in tokens
        assert tokens == ["ʃ", "øː", "n"]

    def test_secondary_stress_stripped(self):
        tokens = ipa_to_phoneme_list("ˌaʊs")
        assert "ˌ" not in tokens
        assert tokens == ["aʊ", "s"]

    def test_syllable_dot_stripped(self):
        tokens = ipa_to_phoneme_list("kœ.nən")
        assert "." not in "".join(tokens)
        assert tokens == ["k", "œ", "n", "ə", "n"]


class TestEdgeCases:
    def test_empty_string(self):
        assert ipa_to_phoneme_list("") == []

    def test_single_phoneme(self):
        assert ipa_to_phoneme_list("a") == ["a"]

    def test_whitespace_ignored(self):
        tokens = ipa_to_phoneme_list("a b")
        assert tokens == ["a", "b"]

    def test_pure_stress_marks_give_empty(self):
        assert ipa_to_phoneme_list("ˈˌ") == []

    def test_length_mark_alone(self):
        # Lone length mark with no preceding token — should result in empty
        # because ː on its own just attaches to nothing meaningful
        tokens = ipa_to_phoneme_list("ː")
        # The code attaches ː to previous token, but there is none,
        # so it should be empty or just ":"
        # Looking at code: if tokens is empty, ː is silently skipped
        assert tokens == []
