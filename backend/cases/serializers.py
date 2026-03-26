from rest_framework import serializers

from .models import Answer, CaseSession, Noun


class NounSerializer(serializers.ModelSerializer):
    article = serializers.CharField(source="get_article", read_only=True)

    class Meta:
        model = Noun
        fields = ["id", "word", "gender", "article"]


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
    audio_url = serializers.CharField(allow_null=True)


class TrialResponseSerializer(serializers.Serializer):
    nouns = TrialNounSerializer(many=True)


class PlacementSerializer(serializers.Serializer):
    noun_id = serializers.IntegerField()
    bucket = serializers.ChoiceField(choices=["der", "die", "das"])


class AnswerSubmitSerializer(serializers.Serializer):
    placements = PlacementSerializer(many=True)

    def validate_placements(self, value):
        if len(value) != 3:
            raise serializers.ValidationError("Exactly 3 placements required.")
        return value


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
        if len(value) != 8:
            raise serializers.ValidationError("Exactly 8 answers required.")
        return value


class PlacementResultSerializer(serializers.Serializer):
    batch_size = serializers.IntegerField()
    neuter_boost = serializers.BooleanField()
