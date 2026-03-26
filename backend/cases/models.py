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

    def __str__(self):
        return f"{self.get_article()} {self.word}"

    def get_article(self):
        return {"M": "der", "F": "die", "N": "das"}[self.gender]
