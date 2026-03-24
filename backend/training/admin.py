from django.contrib import admin

from .models import MinimalPair, Session, Trial


@admin.register(MinimalPair)
class MinimalPairAdmin(admin.ModelAdmin):
    list_display = ["word_a", "word_b"]


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ["id", "correct_count", "completed", "created_at"]
    list_filter = ["completed"]


@admin.register(Trial)
class TrialAdmin(admin.ModelAdmin):
    list_display = ["session", "pair", "presented", "answer", "correct"]
    list_filter = ["correct"]
