import logging

from rest_framework.decorators import api_view, throttle_classes
from rest_framework.throttling import UserRateThrottle, AnonRateThrottle
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from core.models import TextAnalysis
from integrations.analyzer_service import analyze_text
from .serializers import AnalyzeTextSerializer, AnalysisSerializer

logger = logging.getLogger(__name__)

class AnalyzeUserThrottle(UserRateThrottle):
    rate = '20/min'

class AnalyzeAnonThrottle(AnonRateThrottle):
    rate = '5/min'

@api_view(['POST'])
@throttle_classes([AnalyzeUserThrottle, AnalyzeAnonThrottle])
def analyze_text_api(request):
    serializer = AnalyzeTextSerializer(data=request.data)
    if serializer.is_valid():
        text = serializer.validated_data['text']
        user = request.user if request.user.is_authenticated else None
        try:
            # Pass user and save_to_db to singleton wrapper
            result = analyze_text(text, user=user, save_to_db=True)
            return Response(result, status=status.HTTP_200_OK)
        except RuntimeError as e:
            # Our controlled errors
            return Response(
                {"error": str(e)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
                content_type="application/json",
            )
        except Exception as e:
            # Unexpected errors
            logger.exception("Unhandled exception in analyze_text_api")
            return Response(
                {"error": "Internal server error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content_type="application/json",
            )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@throttle_classes([AnalyzeUserThrottle, AnalyzeAnonThrottle])
def search_analysis(request):
    sentiment = request.query_params.get('sentiment')
    keyword = request.query_params.get('keyword')
    topic = request.query_params.get('topic')

    qs = TextAnalysis.objects.all()

    if sentiment:
        qs = qs.filter(sentiment__iexact=sentiment)

    if keyword:
        qs = qs.filter(keywords__icontains=keyword.lower())  # works with ArrayField

    if topic:
        qs = qs.filter(topics__icontains=topic.lower())
    qs = qs.order_by('-pk')
    paginator = PageNumberPagination()
    paginator.page_size = 10  # override default page size
    paginated_qs = paginator.paginate_queryset(qs, request)

    serializer = AnalysisSerializer(paginated_qs, many=True)
    return paginator.get_paginated_response(serializer.data)
