"""Tests for formant_analyzer diagnosis logic.

We test the _diagnose function directly to avoid needing Parselmouth / audio files.
"""

import pytest

parselmouth = pytest.importorskip("parselmouth", reason="parselmouth not installed")

from backend.analysis.formant_analyzer import _diagnose, FormantResult, _ROUNDED_VOWELS


class TestDiagnoseCorrect:
    def test_correct_when_both_ok(self):
        result = _diagnose("øː", f1=390.0, f2=1500.0,
                           f1_exp=390.0, f2_exp=1500.0,
                           f1_ok=True, f2_ok=True)
        assert result == "correct"

    def test_correct_for_non_rounded_vowel(self):
        result = _diagnose("iː", f1=300.0, f2=2200.0,
                           f1_exp=300.0, f2_exp=2200.0,
                           f1_ok=True, f2_ok=True)
        assert result == "correct"


class TestDiagnoseUnrounded:
    """For rounded vowels (yː, ʏ, øː, œ), F2 too high => unrounded."""

    def test_unrounded_oe(self):
        result = _diagnose("øː", f1=390.0, f2=1900.0,
                           f1_exp=390.0, f2_exp=1500.0,
                           f1_ok=True, f2_ok=False)
        assert result == "unrounded"

    def test_unrounded_y_long(self):
        result = _diagnose("yː", f1=290.0, f2=2200.0,
                           f1_exp=290.0, f2_exp=1800.0,
                           f1_ok=True, f2_ok=False)
        assert result == "unrounded"

    def test_unrounded_Y_short(self):
        result = _diagnose("ʏ", f1=390.0, f2=2100.0,
                           f1_exp=390.0, f2_exp=1700.0,
                           f1_ok=True, f2_ok=False)
        assert result == "unrounded"

    def test_unrounded_oe_open(self):
        result = _diagnose("œ", f1=480.0, f2=1800.0,
                           f1_exp=480.0, f2_exp=1400.0,
                           f1_ok=True, f2_ok=False)
        assert result == "unrounded"

    def test_rounded_vowel_f2_low_not_unrounded(self):
        """If F2 is too LOW for a rounded vowel, it's not unrounded — it's too_back."""
        result = _diagnose("øː", f1=390.0, f2=1100.0,
                           f1_exp=390.0, f2_exp=1500.0,
                           f1_ok=True, f2_ok=False)
        assert result == "too_back"

    def test_all_rounded_vowels_in_set(self):
        assert _ROUNDED_VOWELS == {"yː", "ʏ", "øː", "œ"}


class TestDiagnoseDirectional:
    def test_too_open(self):
        result = _diagnose("iː", f1=400.0, f2=2200.0,
                           f1_exp=300.0, f2_exp=2200.0,
                           f1_ok=False, f2_ok=True)
        assert result == "too_open"

    def test_too_close(self):
        result = _diagnose("a", f1=500.0, f2=1500.0,
                           f1_exp=700.0, f2_exp=1500.0,
                           f1_ok=False, f2_ok=True)
        assert result == "too_close"

    def test_too_front(self):
        result = _diagnose("uː", f1=300.0, f2=1500.0,
                           f1_exp=300.0, f2_exp=800.0,
                           f1_ok=True, f2_ok=False)
        assert result == "too_front"

    def test_too_back(self):
        result = _diagnose("iː", f1=300.0, f2=1500.0,
                           f1_exp=300.0, f2_exp=2200.0,
                           f1_ok=True, f2_ok=False)
        assert result == "too_back"

    def test_both_f1_and_f2_off(self):
        result = _diagnose("ə", f1=600.0, f2=800.0,
                           f1_exp=450.0, f2_exp=1400.0,
                           f1_ok=False, f2_ok=False)
        assert "too_open" in result
        assert "too_back" in result


class TestFormantResultDataclass:
    def test_formant_result_creation(self):
        fr = FormantResult(
            phoneme="øː",
            f1_measured=400.0,
            f2_measured=1500.0,
            f1_expected=390.0,
            f2_expected=1500.0,
            f1_ok=True,
            f2_ok=True,
            diagnosis="correct",
        )
        assert fr.phoneme == "øː"
        assert fr.diagnosis == "correct"

    def test_formant_result_is_frozen(self):
        fr = FormantResult(
            phoneme="øː", f1_measured=400.0, f2_measured=1500.0,
            f1_expected=390.0, f2_expected=1500.0,
            f1_ok=True, f2_ok=True, diagnosis="correct",
        )
        with pytest.raises(AttributeError):
            fr.diagnosis = "changed"  # type: ignore[misc]
