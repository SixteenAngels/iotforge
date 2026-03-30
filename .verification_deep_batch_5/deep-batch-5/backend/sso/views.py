from rest_framework import viewsets
from .models import SSOProvider, SSOSession
from .serializers import SSOProviderSerializer, SSOSessionSerializer

class SSOProviderViewSet(viewsets.ModelViewSet):
    queryset=SSOProvider.objects.all()
    serializer_class=SSOProviderSerializer

class SSOSessionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=SSOSession.objects.select_related("provider").all()
    serializer_class=SSOSessionSerializer
