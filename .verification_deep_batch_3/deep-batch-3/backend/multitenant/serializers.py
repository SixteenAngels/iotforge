from rest_framework import serializers
from .models import Tenant, TenantMembership

class TenantSerializer(serializers.ModelSerializer):
    class Meta:
        model=Tenant
        fields="__all__"

class TenantMembershipSerializer(serializers.ModelSerializer):
    username=serializers.CharField(source="user.username", read_only=True)
    tenant_name=serializers.CharField(source="tenant.name", read_only=True)
    class Meta:
        model=TenantMembership
        fields="__all__"
