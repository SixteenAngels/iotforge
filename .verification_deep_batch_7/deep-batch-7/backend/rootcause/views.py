from rest_framework import viewsets
from .models import Incident, RootCauseHint
from .serializers import IncidentSerializer, RootCauseHintSerializer

class IncidentViewSet(viewsets.ModelViewSet):
    queryset=Incident.objects.all()
    serializer_class=IncidentSerializer

class RootCauseHintViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=RootCauseHint.objects.select_related("incident").all()
    serializer_class=RootCauseHintSerializer
