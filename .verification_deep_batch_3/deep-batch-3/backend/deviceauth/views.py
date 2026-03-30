import secrets
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import DeviceCredential
from .serializers import DeviceCredentialSerializer

class DeviceCredentialViewSet(viewsets.ModelViewSet):
    queryset=DeviceCredential.objects.select_related("device").all()
    serializer_class=DeviceCredentialSerializer

    @action(detail=True, methods=["post"])
    def rotate(self, request, pk=None):
        credential=self.get_object()
        credential.token=secrets.token_hex(16)
        credential.save(update_fields=["token"])
        return Response(DeviceCredentialSerializer(credential).data, status=status.HTTP_200_OK)
