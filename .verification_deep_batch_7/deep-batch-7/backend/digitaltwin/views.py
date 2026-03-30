from rest_framework import viewsets
from .models import DigitalTwin, TwinScenario
from .serializers import DigitalTwinSerializer, TwinScenarioSerializer

class DigitalTwinViewSet(viewsets.ModelViewSet):
    queryset=DigitalTwin.objects.select_related("device").all()
    serializer_class=DigitalTwinSerializer

class TwinScenarioViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=TwinScenario.objects.select_related("twin", "twin__device").all()
    serializer_class=TwinScenarioSerializer
