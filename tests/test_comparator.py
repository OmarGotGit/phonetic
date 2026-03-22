"""Tests for backend.analysis.comparator."""

import pytest

from backend.analysis.comparator import (
    ComparisonResult,
    PhonemeError,
    _sub_cost,
    compare,
)


class TestPerfectMatch:
    def test_identical_ipa_gives_score_1(self):
        result = compare("ʃøːn", "ʃøːn")
        assert result.score == pytest.approx(1.0)
        assert result.errors == []

    def test_empty_strings_give_score_1(self):
        result = compare("", "")
        assert result.score == pytest.approx(1.0)
        assert result.errors == []


class TestKnownSubstitution:
    def test_oe_to_e_expected_substitution(self):
        """øː → eː is a known Egyptian Arabic error (typical_substitution)."""
        result = compare("ʃøːn", "ʃeːn")
        assert result.score < 1.0
        assert len(result.errors) == 1
        err = result.errors[0]
        assert err.error_type == "substitution"
        assert err.reference == "øː"
        assert err.predicted == "eː"
        assert err.is_expected_substitution is True
        assert err.db_entry is not None
        assert err.db_entry.ipa == "øː"

    def test_p_to_b_expected_substitution(self):
        """p → b is a known Egyptian Arabic error."""
        result = compare("paʊzə", "baʊzə")
        assert len(result.errors) == 1
        err = result.errors[0]
        assert err.reference == "p"
        assert err.predicted == "b"
        assert err.is_expected_substitution is True

    def test_y_to_i_expected_substitution(self):
        """yː → iː is the classic rounded vowel unrounding."""
        result = compare("yːbɐ", "iːbɐ")
        sub_errors = [e for e in result.errors if e.error_type == "substitution"]
        assert len(sub_errors) == 1
        assert sub_errors[0].reference == "yː"
        assert sub_errors[0].predicted == "iː"
        assert sub_errors[0].is_expected_substitution is True


class TestDeletion:
    def test_deleted_phoneme(self):
        """Predict missing a phoneme from the reference."""
        result = compare("nɪçt", "nɪt")
        deletions = [e for e in result.errors if e.error_type == "deletion"]
        assert len(deletions) == 1
        assert deletions[0].reference == "ç"
        assert deletions[0].predicted is None

    def test_deletion_score_less_than_1(self):
        result = compare("nɪçt", "nɪt")
        assert result.score < 1.0


class TestInsertion:
    def test_inserted_phoneme(self):
        """Predict has an extra phoneme not in reference."""
        result = compare("naːx", "naːəx")
        insertions = [e for e in result.errors if e.error_type == "insertion"]
        assert len(insertions) == 1
        assert insertions[0].predicted == "ə"
        assert insertions[0].reference is None

    def test_insertion_score_less_than_1(self):
        result = compare("naːx", "naːəx")
        assert result.score < 1.0


class TestSimilarityCosts:
    def test_similar_pair_lower_cost_than_unrelated(self):
        """Known similar pairs should have lower substitution cost."""
        # øː ↔ eː cost should be < 1.0 (the default for unrelated)
        cost_similar = _sub_cost("øː", "eː")
        assert cost_similar < 1.0
        assert cost_similar == pytest.approx(0.3)

    def test_identical_cost_zero(self):
        assert _sub_cost("a", "a") == pytest.approx(0.0)

    def test_unrelated_cost_1(self):
        assert _sub_cost("p", "ə") == pytest.approx(1.0)

    def test_symmetry(self):
        assert _sub_cost("yː", "iː") == _sub_cost("iː", "yː")

    def test_voicing_pair_cost(self):
        assert _sub_cost("p", "b") == pytest.approx(0.3)

    def test_length_pair_cost(self):
        assert _sub_cost("yː", "ʏ") == pytest.approx(0.2)


class TestComparisonResultStructure:
    def test_result_has_alignment(self):
        result = compare("ʃøːn", "ʃeːn")
        assert len(result.alignment) > 0
        assert all(isinstance(pair, tuple) and len(pair) == 2 for pair in result.alignment)

    def test_result_has_phoneme_scores(self):
        result = compare("ʃøːn", "ʃeːn")
        assert len(result.phoneme_scores) == len(result.alignment)

    def test_score_clamped_to_0_1(self):
        result = compare("ʃøːn", "ʃeːn")
        assert 0.0 <= result.score <= 1.0
