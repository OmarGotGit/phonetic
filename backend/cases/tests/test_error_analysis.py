from django.test import TestCase

from cases.error_analysis import detect_error_patterns, get_intervention
from cases.models import Answer, CaseSession, Noun


class DetectErrorPatternsTest(TestCase):
    def setUp(self):
        self.session = CaseSession.objects.create(session_key="test-errors")
        self.neuter_noun = Noun.objects.create(word="Buch", gender="N")
        self.masc_noun = Noun.objects.create(word="Tisch", gender="M")
        self.fem_noun = Noun.objects.create(word="Lampe", gender="F")

    def _answer(self, noun, given):
        Answer.objects.create(
            session=self.session,
            noun=noun,
            expected=noun.get_article(),
            given=given,
            is_correct=(given == noun.get_article()),
        )

    def test_no_patterns_when_few_answers(self):
        self._answer(self.neuter_noun, "der")
        patterns = detect_error_patterns("test-errors")
        self.assertEqual(patterns, [])

    def test_neuter_as_masculine_detected(self):
        # 5 neuter answers, 3 placed as "der" (60% > 40%)
        for _ in range(3):
            self._answer(self.neuter_noun, "der")
        for _ in range(2):
            self._answer(self.neuter_noun, "das")
        patterns = detect_error_patterns("test-errors")
        slugs = [p["pattern"] for p in patterns]
        self.assertIn("NEUTER_AS_MASCULINE", slugs)

    def test_neuter_as_masculine_not_triggered_below_threshold(self):
        # 5 neuter answers, 1 placed as "der" (20% < 40%)
        self._answer(self.neuter_noun, "der")
        for _ in range(4):
            self._answer(self.neuter_noun, "das")
        patterns = detect_error_patterns("test-errors")
        slugs = [p["pattern"] for p in patterns]
        self.assertNotIn("NEUTER_AS_MASCULINE", slugs)

    def test_feminine_default_detected(self):
        # 10 answers, 6 are "die" (60% > 50%)
        for _ in range(6):
            self._answer(self.masc_noun, "die")
        for _ in range(4):
            self._answer(self.fem_noun, "die")
        patterns = detect_error_patterns("test-errors")
        slugs = [p["pattern"] for p in patterns]
        self.assertIn("FEMININE_DEFAULT", slugs)


class GetInterventionTest(TestCase):
    def setUp(self):
        self.session = CaseSession.objects.create(session_key="test-intervene")
        self.noun = Noun.objects.create(word="Kind", gender="N")

    def test_no_intervention_with_fewer_than_3_errors(self):
        for _ in range(2):
            Answer.objects.create(
                session=self.session,
                noun=self.noun,
                expected="das",
                given="der",
                is_correct=False,
            )
        result = get_intervention("test-intervene", self.noun)
        self.assertIsNone(result)

    def test_intervention_after_3_consecutive_errors(self):
        for _ in range(3):
            Answer.objects.create(
                session=self.session,
                noun=self.noun,
                expected="das",
                given="der",
                is_correct=False,
            )
        result = get_intervention("test-intervene", self.noun)
        self.assertIsNotNone(result)
        self.assertIn("das Kind", result["hint"])

    def test_no_intervention_if_recent_correct(self):
        Answer.objects.create(
            session=self.session, noun=self.noun,
            expected="das", given="der", is_correct=False,
        )
        Answer.objects.create(
            session=self.session, noun=self.noun,
            expected="das", given="der", is_correct=False,
        )
        Answer.objects.create(
            session=self.session, noun=self.noun,
            expected="das", given="das", is_correct=True,
        )
        result = get_intervention("test-intervene", self.noun)
        self.assertIsNone(result)
