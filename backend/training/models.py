from django.db import models

TRIALS_PER_SESSION = 20
PASS_THRESHOLD = 0.85
CONSECUTIVE_PASSES_REQUIRED = 3


class MinimalPair(models.Model):
    """Two German words differing only by /p/ vs /b/."""

    word_a = models.CharField(max_length=100, help_text="Word with /p/")
    word_b = models.CharField(max_length=100, help_text="Word with /b/")
    audio_a = models.FileField(upload_to="audio/pairs/", blank=True)
    audio_b = models.FileField(upload_to="audio/pairs/", blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.word_a} / {self.word_b}"


class Session(models.Model):
    """A same-or-different perception session (20 trials)."""

    correct_count = models.PositiveSmallIntegerField(default=0)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Session {self.pk} ({self.score_pct}%)"

    @property
    def score_pct(self):
        return round(self.correct_count / TRIALS_PER_SESSION * 100)

    @property
    def passed(self):
        return self.completed and self.score_pct >= PASS_THRESHOLD * 100


class Trial(models.Model):
    """A single same-or-different trial within a session."""

    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name="trials")
    pair = models.ForeignKey(MinimalPair, on_delete=models.CASCADE)
    PRESENTED_CHOICES = [
        ("same_a", "same_a"),
        ("same_b", "same_b"),
        ("different", "different"),
    ]
    ANSWER_CHOICES = [
        ("same", "same"),
        ("different", "different"),
    ]

    presented = models.CharField(max_length=10, choices=PRESENTED_CHOICES)
    answer = models.CharField(max_length=10, choices=ANSWER_CHOICES)
    correct = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
