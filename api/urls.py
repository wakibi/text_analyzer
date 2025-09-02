# myapp/urls.py
from django.urls import path
from .views import analyze_text_api, search_analysis

urlpatterns = [
    path('analyze/', analyze_text_api, name='analyze-text-api'),
    path("search/", search_analysis, name="search-analysis"),
]
