from rest_framework import serializers
from .models import SecurityPolicy, SecurityCheck

class SecurityPolicySerializer(serializers.ModelSerializer):
    class Meta:
        model=SecurityPolicy
        fields="__all__"

class SecurityCheckSerializer(serializers.ModelSerializer):
    policy_name=serializers.CharField(source="policy.name", read_only=True)
    class Meta:
        model=SecurityCheck
        fields="__all__"
