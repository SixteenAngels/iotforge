from rest_framework import serializers
from .models import AutomationRule

class AutomationRuleSerializer(serializers.ModelSerializer):
    device_id=serializers.CharField(source="device.device_id", read_only=True)
    class Meta:
        model=AutomationRule
        fields="__all__"
