from rest_framework import viewsets
from .models import SecurityPolicy, SecurityCheck
from .serializers import SecurityPolicySerializer, SecurityCheckSerializer

class SecurityPolicyViewSet(viewsets.ModelViewSet):
    queryset=SecurityPolicy.objects.all()
    serializer_class=SecurityPolicySerializer

class SecurityCheckViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=SecurityCheck.objects.select_related("policy").all()
    serializer_class=SecurityCheckSerializer
