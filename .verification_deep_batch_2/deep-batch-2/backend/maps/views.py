from rest_framework import viewsets
from .models import DeviceLocation, Geofence
from .serializers import DeviceLocationSerializer, GeofenceSerializer

class DeviceLocationViewSet(viewsets.ModelViewSet):
    queryset=DeviceLocation.objects.select_related("device").all()
    serializer_class=DeviceLocationSerializer

class GeofenceViewSet(viewsets.ModelViewSet):
    queryset=Geofence.objects.all()
    serializer_class=GeofenceSerializer
