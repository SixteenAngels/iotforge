import secrets
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import ProvisioningProfile, ClaimCode
from .serializers import ProvisioningProfileSerializer, ClaimCodeSerializer

class ProvisioningProfileViewSet(viewsets.ModelViewSet):
    queryset=ProvisioningProfile.objects.all()
    serializer_class=ProvisioningProfileSerializer

    @action(detail=True, methods=["post"])
    def issue(self, request, pk=None):
        profile=self.get_object()
        code=ClaimCode.objects.create(profile=profile, code=secrets.token_hex(4))
        return Response(ClaimCodeSerializer(code).data, status=status.HTTP_201_CREATED)

class ClaimCodeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=ClaimCode.objects.select_related("profile").all()
    serializer_class=ClaimCodeSerializer
