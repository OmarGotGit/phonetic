from django.test import TestCase

from cases.models import Answer, CaseSession, Noun
from cases.trial_engine import evaluate_answers, select_trial


class SelectTrialTest(TestCase):
    def setUp(self):
        # Create nouns: 3 per gender
        for word in ["Tisch", "Stuhl", "Hund"]:
            Noun.objects.create(word=word, gender="M")
        for word in ["Katze", "Lampe", "Blume"]:
            Noun.objects.create(word=word, gender="F")
        for word in ["Buch", "Haus", "Kind"]:
            Noun.objects.create(word=word, gender="N")
        self.session = CaseSession.objects.create(session_key="test-select")

    def test_returns_three_nouns(self):
        nouns = select_trial(self.session)
        self.assertEqual(len(nouns), 3)

    def test_one_per_gender(self):
        nouns = select_trial(self.session)
        genders = sorted(n.gender for n in nouns)
        self.assertEqual(genders, ["F", "M", "N"])

    def test_avoids_previous_trial_nouns(self):
        # Record answers for first trial
        first_nouns = select_trial(self.session)
        for noun in first_nouns:
            Answer.objects.create(
                session=self.session,
                noun=noun,
                expected=noun.get_article(),
                given=noun.get_article(),
                is_correct=True,
            )
        first_ids = {n.id for n in first_nouns}

        # Select second trial — should avoid same nouns (with 3 per gender, guaranteed)
        second_nouns = select_trial(self.session)
        second_ids = {n.id for n in second_nouns}
        self.assertTrue(first_ids.isdisjoint(second_ids))

    def test_error_weighting_favors_missed_nouns(self):
        # Create many errors on one specific noun via a separate session
        # (so previous-trial exclusion doesn't interfere)
        other_session = CaseSession.objects.create(session_key="test-select")
        target = Noun.objects.filter(gender="M").first()
        for _ in range(10):
            Answer.objects.create(
                session=other_session,
                noun=target,
                expected="der",
                given="die",
                is_correct=False,
            )

        # Use a fresh session for selection (no previous trial to exclude)
        fresh = CaseSession.objects.create(session_key="test-select")
        appearances = 0
        trials = 50
        for _ in range(trials):
            nouns = select_trial(fresh)
            if any(n.id == target.id for n in nouns):
                appearances += 1

        # With weighting, should appear significantly more than 1/3 of the time
        self.assertGreater(appearances, trials * 0.4)


class EvaluateAnswersTest(TestCase):
    def setUp(self):
        self.nouns = [
            Noun.objects.create(word="Tisch", gender="M"),
            Noun.objects.create(word="Katze", gender="F"),
            Noun.objects.create(word="Buch", gender="N"),
        ]

    def test_all_correct(self):
        placements = [
            {"noun_id": self.nouns[0].id, "bucket": "der"},
            {"noun_id": self.nouns[1].id, "bucket": "die"},
            {"noun_id": self.nouns[2].id, "bucket": "das"},
        ]
        results = evaluate_answers(self.nouns, placements)
        self.assertTrue(all(r["is_correct"] for r in results))

    def test_mixed_results(self):
        placements = [
            {"noun_id": self.nouns[0].id, "bucket": "der"},
            {"noun_id": self.nouns[1].id, "bucket": "der"},  # wrong
            {"noun_id": self.nouns[2].id, "bucket": "das"},
        ]
        results = evaluate_answers(self.nouns, placements)
        self.assertTrue(results[0]["is_correct"])
        self.assertFalse(results[1]["is_correct"])
        self.assertTrue(results[2]["is_correct"])
        self.assertEqual(results[1]["expected"], "die")
