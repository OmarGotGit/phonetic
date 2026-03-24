from rest_framework import serializers

from .models import MinimalPair, Session, Trial, TRIALS_PER_SESSION


class MinimalPairSerializer(serializers.ModelSerializer):
    class Meta:
        model = MinimalPair
        fields = ["id", "word_a", "word_b"]


class TrialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trial
        fields = ["id", "pair", "presented", "answer", "correct", "created_at"]
        read_only_fields = ["correct", "created_at"]


class SessionSerializer(serializers.ModelSerializer):
    trials = TrialSerializer(many=True, read_only=True)
    score_pct = serializers.IntegerField(read_only=True)
    passed = serializers.BooleanField(read_only=True)

    class Meta:
        model = Session
        fields = [
            "id",
            "correct_count",
            "completed",
            "score_pct",
            "passed",
            "created_at",
            "trials",
        ]
        read_only_fields = [
            "correct_count",
            "completed",
            "score_pct",
            "passed",
            "created_at",
        ]
