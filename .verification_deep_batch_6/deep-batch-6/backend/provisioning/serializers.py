from rest_framework import serializers
from .models import ProvisioningProfile, ClaimCode

class ProvisioningProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model=ProvisioningProfile
        fields="__all__"

class ClaimCodeSerializer(serializers.ModelSerializer):
    profile_name=serializers.CharField(source="profile.name", read_only=True)
    class Meta:
        model=ClaimCode
        fields="__all__"
