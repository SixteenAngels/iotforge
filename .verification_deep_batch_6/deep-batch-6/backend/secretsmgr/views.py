from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import SecretReference, SecretRotation
from .serializers import SecretReferenceSerializer, SecretRotationSerializer

class SecretReferenceViewSet(viewsets.ModelViewSet):
    queryset=SecretReference.objects.all()
    serializer_class=SecretReferenceSerializer

    @action(detail=True, methods=["post"])
    def rotate(self, request, pk=None):
        secret=self.get_object()
        rotation=SecretRotation.objects.create(secret=secret, status="completed")
        return Response(SecretRotationSerializer(rotation).data, status=status.HTTP_201_CREATED)

class SecretRotationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=SecretRotation.objects.select_related("secret").all()
    serializer_class=SecretRotationSerializer
