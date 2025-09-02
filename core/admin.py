from django.contrib import admin

from core.models import TextAnalysis
# Register your models here.

@admin.register(TextAnalysis)
class TextAnalysisAdmin(admin.ModelAdmin):
    list_display = ("title", "sentiment", "topics", "keywords")
    search_fields = ("title", "sentiment")
