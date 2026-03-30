from rest_framework import serializers
from .models import DigitalTwin, TwinScenario

class DigitalTwinSerializer(serializers.ModelSerializer):
    device_id=serializers.CharField(source="device.device_id", read_only=True)
    class Meta:
        model=DigitalTwin
        fields="__all__"

class TwinScenarioSerializer(serializers.ModelSerializer):
    device_id=serializers.CharField(source="twin.device.device_id", read_only=True)
    class Meta:
        model=TwinScenario
        fields="__all__"
