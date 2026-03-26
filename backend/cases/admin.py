from django.contrib import admin

from .models import Answer, CaseSession, Noun


@admin.register(Noun)
class NounAdmin(admin.ModelAdmin):
    list_display = ["word", "gender"]
    list_filter = ["gender"]
    search_fields = ["word"]


@admin.register(CaseSession)
class CaseSessionAdmin(admin.ModelAdmin):
    list_display = ["id", "session_key", "trial_count", "correct_count", "completed", "created_at"]
    list_filter = ["completed"]


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ["session", "noun", "expected", "given", "is_correct"]
    list_filter = ["is_correct"]
