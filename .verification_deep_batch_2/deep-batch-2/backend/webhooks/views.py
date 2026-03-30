from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import OutboundWebhook, WebhookDelivery
from .serializers import OutboundWebhookSerializer, WebhookDeliverySerializer

class OutboundWebhookViewSet(viewsets.ModelViewSet):
    queryset=OutboundWebhook.objects.all()
    serializer_class=OutboundWebhookSerializer

    @action(detail=True, methods=["post"])
    def fire(self, request, pk=None):
        hook=self.get_object()
        delivery=WebhookDelivery.objects.create(webhook=hook, status_code=202, payload={"event": hook.event, "source": "iotforge"})
        return Response(WebhookDeliverySerializer(delivery).data, status=status.HTTP_201_CREATED)

class WebhookDeliveryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=WebhookDelivery.objects.select_related("webhook").all()
    serializer_class=WebhookDeliverySerializer
