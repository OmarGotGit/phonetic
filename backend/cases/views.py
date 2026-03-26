from django.db import transaction
from django.db.models import F
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Answer, CaseSession, Noun
from .serializers import (
    AnswerFeedbackSerializer,
    AnswerSubmitSerializer,
    CaseSessionSerializer,
    TrialResponseSerializer,
)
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
                    "audio_url": n.audio.url if hasattr(n, "audio") and n.audio else None,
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
        if len(nouns) != 3:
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
        return Response(feedback.data, status=status.HTTP_201_CREATED)
