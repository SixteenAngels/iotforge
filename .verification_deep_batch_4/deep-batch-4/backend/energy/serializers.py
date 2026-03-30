from rest_framework import serializers
from .models import EnergyProfile, EnergySnapshot

class EnergyProfileSerializer(serializers.ModelSerializer):
    device_id=serializers.CharField(source="device.device_id", read_only=True)
    class Meta:
        model=EnergyProfile
        fields="__all__"

class EnergySnapshotSerializer(serializers.ModelSerializer):
    device_id=serializers.CharField(source="device.device_id", read_only=True)
    class Meta:
        model=EnergySnapshot
        fields="__all__"
