from rest_framework import serializers
from .models import ForecastModel, ForecastPoint

class ForecastModelSerializer(serializers.ModelSerializer):
    device_id=serializers.CharField(source="device.device_id", read_only=True)
    class Meta:
        model=ForecastModel
        fields="__all__"

class ForecastPointSerializer(serializers.ModelSerializer):
    model_name=serializers.CharField(source="model.name", read_only=True)
    class Meta:
        model=ForecastPoint
        fields="__all__"
