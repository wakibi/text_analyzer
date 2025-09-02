from rest_framework import serializers
from core.models import TextAnalysis

class AnalyzeTextSerializer(serializers.Serializer):
    text = serializers.CharField(required=True, allow_blank=False)

class AnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = TextAnalysis
        fields = ['id', 'text', 'title', 'sentiment', 'topics', 'keywords']
