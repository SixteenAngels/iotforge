from rest_framework import serializers
from .models import DeviceCredential

class DeviceCredentialSerializer(serializers.ModelSerializer):
    device_id=serializers.CharField(source="device.device_id", read_only=True)
    class Meta:
        model=DeviceCredential
        fields="__all__"
