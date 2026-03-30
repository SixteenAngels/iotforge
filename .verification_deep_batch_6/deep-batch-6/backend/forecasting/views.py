from rest_framework import viewsets
from .models import ForecastModel, ForecastPoint
from .serializers import ForecastModelSerializer, ForecastPointSerializer

class ForecastModelViewSet(viewsets.ModelViewSet):
    queryset=ForecastModel.objects.select_related("device").all()
    serializer_class=ForecastModelSerializer

class ForecastPointViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=ForecastPoint.objects.select_related("model").all()
    serializer_class=ForecastPointSerializer
