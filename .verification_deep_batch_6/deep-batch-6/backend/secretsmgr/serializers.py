from rest_framework import serializers
from .models import SecretReference, SecretRotation

class SecretReferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model=SecretReference
        fields="__all__"

class SecretRotationSerializer(serializers.ModelSerializer):
    secret_name=serializers.CharField(source="secret.name", read_only=True)
    class Meta:
        model=SecretRotation
        fields="__all__"
