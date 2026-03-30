from rest_framework import viewsets
from .models import MetricSample
from .serializers import MetricSampleSerializer

class MetricSampleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=MetricSample.objects.all()
    serializer_class=MetricSampleSerializer
