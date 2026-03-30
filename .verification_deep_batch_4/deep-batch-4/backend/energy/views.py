from rest_framework import viewsets
from .models import EnergyProfile, EnergySnapshot
from .serializers import EnergyProfileSerializer, EnergySnapshotSerializer

class EnergyProfileViewSet(viewsets.ModelViewSet):
    queryset=EnergyProfile.objects.select_related("device").all()
    serializer_class=EnergyProfileSerializer

class EnergySnapshotViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=EnergySnapshot.objects.select_related("device").all()
    serializer_class=EnergySnapshotSerializer
