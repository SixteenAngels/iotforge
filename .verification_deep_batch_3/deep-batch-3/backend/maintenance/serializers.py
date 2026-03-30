from rest_framework import serializers
from .models import MaintenancePlan, ServiceLog

class MaintenancePlanSerializer(serializers.ModelSerializer):
    device_id=serializers.CharField(source="device.device_id", read_only=True)
    class Meta:
        model=MaintenancePlan
        fields="__all__"

class ServiceLogSerializer(serializers.ModelSerializer):
    plan_name=serializers.CharField(source="plan.name", read_only=True)
    class Meta:
        model=ServiceLog
        fields="__all__"
