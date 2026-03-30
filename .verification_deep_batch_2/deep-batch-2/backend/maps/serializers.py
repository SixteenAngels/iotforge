from rest_framework import serializers
from .models import DeviceLocation, Geofence

class DeviceLocationSerializer(serializers.ModelSerializer):
    device_id=serializers.CharField(source="device.device_id", read_only=True)
    class Meta:
        model=DeviceLocation
        fields="__all__"

class GeofenceSerializer(serializers.ModelSerializer):
    class Meta:
        model=Geofence
        fields="__all__"
