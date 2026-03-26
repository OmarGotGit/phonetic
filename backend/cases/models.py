from django.db import models


class Noun(models.Model):
    """A German noun with its grammatical gender."""

    GENDER_CHOICES = [
        ("M", "Masculine"),
        ("F", "Feminine"),
        ("N", "Neuter"),
    ]

    word = models.CharField(max_length=100)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)

    class Meta:
        ordering = ["word"]

    def __repr__(self):
        return f"{self.get_article()} {self.word}"

    def get_article(self):
        return {"M": "der", "F": "die", "N": "das"}[self.gender]


class CaseSession(models.Model):
    """A session of gender-sorting trials."""

    session_key = models.CharField(max_length=36, help_text="Client-generated UUID")
    trial_count = models.PositiveSmallIntegerField(default=0)
    correct_count = models.PositiveSmallIntegerField(default=0)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __repr__(self):
        return f"CaseSession {self.pk} ({self.correct_count}/{self.trial_count})"


class Answer(models.Model):
    """A single noun placement within a trial."""

    session = models.ForeignKey(CaseSession, on_delete=models.CASCADE, related_name="answers")
    noun = models.ForeignKey(Noun, on_delete=models.CASCADE)
    expected = models.CharField(max_length=3, help_text="Correct article (der/die/das)")
    given = models.CharField(max_length=3, help_text="Article chosen by learner")
    is_correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __repr__(self):
        mark = "Y" if self.is_correct else "N"
        return f"[{mark}] {self.noun.word}: {self.given} (expected {self.expected})"
