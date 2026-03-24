from django.db import transaction
from django.db.models import F
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import MinimalPair, Session, Trial, TRIALS_PER_SESSION
from .serializers import MinimalPairSerializer, SessionSerializer, TrialSerializer


class MinimalPairViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """List available minimal pairs."""

    queryset = MinimalPair.objects.all()
    serializer_class = MinimalPairSerializer


class SessionViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    """Create and retrieve training sessions."""

    queryset = Session.objects.prefetch_related("trials")
    serializer_class = SessionSerializer

    @action(detail=True, methods=["post"], url_path="trials")
    def submit_trial(self, request, pk=None):
        """Submit a trial answer for a session."""
        session = self.get_object()

        if session.completed:
            return Response(
                {"detail": "Session is already completed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if session.trials.count() >= TRIALS_PER_SESSION:
            return Response(
                {"detail": "Session already has the maximum number of trials."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = TrialSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        presented = serializer.validated_data["presented"]
        answer = serializer.validated_data["answer"]

        # "same_a" and "same_b" are same-pair presentations; "different" is different
        expected = "same" if presented in ("same_a", "same_b") else "different"
        is_correct = answer == expected

        with transaction.atomic():
            trial = serializer.save(session=session, correct=is_correct)

            if is_correct:
                Session.objects.filter(pk=session.pk).update(
                    correct_count=F("correct_count") + 1,
                )

            if session.trials.count() >= TRIALS_PER_SESSION:
                Session.objects.filter(pk=session.pk).update(completed=True)

        session.refresh_from_db()
        return Response(TrialSerializer(trial).data, status=status.HTTP_201_CREATED)
