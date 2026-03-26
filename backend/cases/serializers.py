from rest_framework import serializers

from .constants import PLACEMENT_NOUN_COUNT, TRIAL_NOUN_COUNT
from .models import Answer, CaseSession, Noun


class NounSerializer(serializers.ModelSerializer):
    article = serializers.CharField(source="get_article", read_only=True)
    audio_url = serializers.SerializerMethodField()

    class Meta:
        model = Noun
        fields = ["id", "word", "gender", "article", "audio_url"]

    def get_audio_url(self, obj):
        return f"/media/audio/cases/{obj.word.lower()}.ogg"


class AnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ["id", "noun", "expected", "given", "is_correct", "created_at"]
        read_only_fields = ["expected", "is_correct", "created_at"]


class CaseSessionSerializer(serializers.ModelSerializer):
    answers = AnswerSerializer(many=True, read_only=True)

    class Meta:
        model = CaseSession
        fields = [
            "id",
            "session_key",
            "trial_count",
            "correct_count",
            "completed",
            "created_at",
            "answers",
        ]
        read_only_fields = [
            "trial_count",
            "correct_count",
            "completed",
            "created_at",
        ]


class TrialNounSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    word = serializers.CharField()
    audio_url = serializers.CharField()


class TrialResponseSerializer(serializers.Serializer):
    nouns = TrialNounSerializer(many=True)


class PlacementSerializer(serializers.Serializer):
    noun_id = serializers.IntegerField()
    bucket = serializers.ChoiceField(choices=["der", "die", "das"])


def _require_exact_count(value, count, label):
    if len(value) != count:
        raise serializers.ValidationError(f"Exactly {count} {label} required.")
    return value


class AnswerSubmitSerializer(serializers.Serializer):
    placements = PlacementSerializer(many=True)

    def validate_placements(self, value):
        return _require_exact_count(value, TRIAL_NOUN_COUNT, "placements")


class AnswerFeedbackSerializer(serializers.Serializer):
    noun_id = serializers.IntegerField()
    word = serializers.CharField()
    expected = serializers.CharField()
    given = serializers.CharField()
    is_correct = serializers.BooleanField()


class PlacementNounSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    word = serializers.CharField()


class PlacementAnswerSerializer(serializers.Serializer):
    noun_id = serializers.IntegerField()
    given = serializers.ChoiceField(choices=["der", "die", "das"])


class PlacementSubmitSerializer(serializers.Serializer):
    session_key = serializers.CharField()
    answers = PlacementAnswerSerializer(many=True)

    def validate_answers(self, value):
        return _require_exact_count(value, PLACEMENT_NOUN_COUNT, "answers")


class PlacementResultSerializer(serializers.Serializer):
    batch_size = serializers.IntegerField()
    neuter_boost = serializers.BooleanField()
