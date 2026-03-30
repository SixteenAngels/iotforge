from rest_framework import viewsets
from .models import TimeSeriesBucket, TimeSeriesPoint
from .serializers import TimeSeriesBucketSerializer, TimeSeriesPointSerializer

class TimeSeriesBucketViewSet(viewsets.ModelViewSet):
    queryset=TimeSeriesBucket.objects.all()
    serializer_class=TimeSeriesBucketSerializer

class TimeSeriesPointViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=TimeSeriesPoint.objects.select_related("bucket").all()
    serializer_class=TimeSeriesPointSerializer
