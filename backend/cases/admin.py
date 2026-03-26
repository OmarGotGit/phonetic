from django.contrib import admin

from .models import Noun


@admin.register(Noun)
class NounAdmin(admin.ModelAdmin):
    list_display = ["word", "gender"]
    list_filter = ["gender"]
    search_fields = ["word"]
