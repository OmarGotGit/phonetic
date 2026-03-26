from django.db import transaction
from django.db.models import F
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .constants import TRIAL_NOUN_COUNT
from .models import Answer, CaseSession, Noun
from .placement import get_placement_nouns, score_placement
from .serializers import (
    AnswerFeedbackSerializer,
    AnswerSubmitSerializer,
    CaseSessionSerializer,
    NounSerializer,
    PlacementNounSerializer,
    PlacementResultSerializer,
    PlacementSubmitSerializer,
    TrialResponseSerializer,
)
from .error_analysis import detect_error_patterns, get_intervention
from .trial_engine import evaluate_answers, select_trial


class CaseSessionViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """Create and manage gender-sorting trial sessions."""

    queryset = CaseSession.objects.prefetch_related("answers")
    serializer_class = CaseSessionSerializer

    @action(detail=True, methods=["get"], url_path="next")
    def next_trial(self, request, pk=None):
        """Get the next trial: 3 nouns to sort into der/die/das buckets."""
        session = self.get_object()

        if session.completed:
            return Response(
                {"detail": "Session is already completed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        nouns = select_trial(session)
        data = {
            "nouns": [
                {
                    "id": n.id,
                    "word": n.word,
                    "audio_url": f"/media/audio/cases/{n.word.lower()}.mp3",
                }
                for n in nouns
            ],
        }
        serializer = TrialResponseSerializer(data)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], url_path="answer")
    def submit_answer(self, request, pk=None):
        """Submit placements for a trial (3 nouns into der/die/das buckets)."""
        session = self.get_object()

        if session.completed:
            return Response(
                {"detail": "Session is already completed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = AnswerSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        placements = serializer.validated_data["placements"]

        # Look up the nouns
        noun_ids = [p["noun_id"] for p in placements]
        nouns = list(Noun.objects.filter(id__in=noun_ids))
        nouns_map = {n.id: n for n in nouns}
        if len(nouns) != TRIAL_NOUN_COUNT:
            return Response(
                {"detail": "One or more noun IDs are invalid."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        results = evaluate_answers(nouns, placements)
        correct_in_trial = sum(1 for r in results if r["is_correct"])

        with transaction.atomic():
            for r in results:
                Answer.objects.create(
                    session=session,
                    noun_id=r["noun_id"],
                    expected=r["expected"],
                    given=r["given"],
                    is_correct=r["is_correct"],
                )
            CaseSession.objects.filter(pk=session.pk).update(
                trial_count=F("trial_count") + 1,
                correct_count=F("correct_count") + correct_in_trial,
            )

        feedback = AnswerFeedbackSerializer(results, many=True)

        # Check for error patterns and interventions
        error_patterns = detect_error_patterns(session.session_key)
        hints = []
        for r in results:
            if not r["is_correct"]:
                noun = nouns_map.get(r["noun_id"])
                if noun:
                    intervention = get_intervention(session.session_key, noun)
                    if intervention:
                        hints.append(intervention)

        response_data = {"results": feedback.data}
        if error_patterns:
            response_data["error_patterns"] = error_patterns
        if hints:
            response_data["hints"] = hints

        return Response(response_data, status=status.HTTP_201_CREATED)


class PlacementViewSet(viewsets.ViewSet):
    """Onboarding placement test to gauge initial gender knowledge."""

    @action(detail=False, methods=["get"], url_path="nouns")
    def get_nouns(self, request):
        """Return 8 nouns for the placement test."""
        nouns = get_placement_nouns()
        serializer = PlacementNounSerializer(nouns, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["post"], url_path="submit")
    def submit(self, request):
        """Submit 8 placement answers and receive scoring."""
        serializer = PlacementSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        answers_data = serializer.validated_data["answers"]

        # Look up nouns to get expected articles
        noun_ids = [a["noun_id"] for a in answers_data]
        nouns = {n.id: n for n in Noun.objects.filter(id__in=noun_ids)}

        scored_answers = []
        for a in answers_data:
            noun = nouns.get(a["noun_id"])
            if not noun:
                return Response(
                    {"detail": f"Invalid noun_id: {a['noun_id']}"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            scored_answers.append({
                "noun_id": noun.id,
                "given": a["given"],
                "expected": noun.get_article(),
            })

        result = score_placement(scored_answers)
        return Response(PlacementResultSerializer(result).data)
