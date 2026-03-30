from rest_framework import serializers
from .models import SSOProvider, SSOSession

class SSOProviderSerializer(serializers.ModelSerializer):
    class Meta:
        model=SSOProvider
        fields="__all__"

class SSOSessionSerializer(serializers.ModelSerializer):
    provider_name=serializers.CharField(source="provider.name", read_only=True)
    class Meta:
        model=SSOSession
        fields="__all__"
