from rest_framework import viewsets
from .models import Tenant, TenantMembership
from .serializers import TenantSerializer, TenantMembershipSerializer

class TenantViewSet(viewsets.ModelViewSet):
    queryset=Tenant.objects.all()
    serializer_class=TenantSerializer

class TenantMembershipViewSet(viewsets.ModelViewSet):
    queryset=TenantMembership.objects.select_related("tenant", "user").all()
    serializer_class=TenantMembershipSerializer
