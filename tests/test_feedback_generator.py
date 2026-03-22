"""Tests for backend.feedback.generator."""

from backend.analysis.comparator import ComparisonResult, PhonemeError
from backend.feedback.contrastive_db import lookup
from backend.feedback.generator import generate_feedback


class TestGermanOutput:
    def test_perfect_result_contains_german(self, perfect_result):
        feedback = generate_feedback(perfect_result, word="schön")
        assert "Ergebnis" in feedback
        assert "schön" in feedback

    def test_error_result_contains_german_error_labels(self, error_result):
        feedback = generate_feedback(error_result, word="Test")
        assert "Ersetzung" in feedback

    def test_feedback_contains_articulation_tip(self, error_result):
        feedback = generate_feedback(error_result, word="Test")
        oe_entry = lookup("øː")
        assert oe_entry is not None
        assert oe_entry.articulation_tip in feedback

    def test_expected_substitution_flagged(self, error_result):
        feedback = generate_feedback(error_result, word="Test")
        assert "typischer Fehler" in feedback

    def test_no_errors_shows_success(self, perfect_result):
        feedback = generate_feedback(perfect_result, word="schön")
        assert "Keine Fehler" in feedback

    def test_ipa_comparison_shown(self, error_result):
        feedback = generate_feedback(error_result, word="Test")
        assert "Referenz" in feedback
        assert "Deine Aussprache" in feedback


class TestEmojiThresholds:
    def test_green_emoji_above_90(self):
        result = ComparisonResult(
            reference_ipa="a", predicted_ipa="a",
            alignment=[("a", "a")], errors=[], score=0.95,
            phoneme_scores=[1.0],
        )
        feedback = generate_feedback(result)
        assert "\U0001f7e2" in feedback

    def test_yellow_emoji_between_70_and_90(self):
        result = ComparisonResult(
            reference_ipa="a", predicted_ipa="b",
            alignment=[("a", "b")], errors=[], score=0.75,
            phoneme_scores=[0.75],
        )
        feedback = generate_feedback(result)
        assert "\U0001f7e1" in feedback

    def test_red_emoji_below_70(self):
        result = ComparisonResult(
            reference_ipa="a", predicted_ipa="b",
            alignment=[("a", "b")], errors=[], score=0.5,
            phoneme_scores=[0.5],
        )
        feedback = generate_feedback(result)
        assert "\U0001f534" in feedback

    def test_boundary_90_is_green(self):
        result = ComparisonResult(
            reference_ipa="a", predicted_ipa="a",
            alignment=[("a", "a")], errors=[], score=0.9,
            phoneme_scores=[0.9],
        )
        feedback = generate_feedback(result)
        assert "\U0001f7e2" in feedback

    def test_boundary_70_is_yellow(self):
        result = ComparisonResult(
            reference_ipa="a", predicted_ipa="b",
            alignment=[("a", "b")], errors=[], score=0.7,
            phoneme_scores=[0.7],
        )
        feedback = generate_feedback(result)
        assert "\U0001f7e1" in feedback


class TestFormantFeedback:
    def test_formant_results_in_output(self, perfect_result):
        class FakeFormant:
            phoneme = "øː"
            f1_measured = 400.0
            f2_measured = 1900.0
            diagnosis = "unrounded"

        feedback = generate_feedback(
            perfect_result,
            formant_results=[FakeFormant()],
            word="schön",
        )
        assert "Vokalqualitätsanalyse" in feedback
        assert "øː" in feedback
        assert "Lippen" in feedback and "gerundet" in feedback


class TestEncouragement:
    def test_high_score_encouragement(self):
        result = ComparisonResult(
            reference_ipa="a", predicted_ipa="a",
            alignment=[("a", "a")], errors=[], score=0.95,
            phoneme_scores=[1.0],
        )
        feedback = generate_feedback(result)
        assert "Sehr gut" in feedback

    def test_low_score_encouragement(self):
        result = ComparisonResult(
            reference_ipa="a", predicted_ipa="b",
            alignment=[("a", "b")], errors=[], score=0.4,
            phoneme_scores=[0.4],
        )
        feedback = generate_feedback(result)
        assert "nochmal" in feedback
