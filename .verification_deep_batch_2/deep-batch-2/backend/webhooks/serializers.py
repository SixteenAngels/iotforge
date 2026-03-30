from rest_framework import serializers
from .models import OutboundWebhook, WebhookDelivery

class OutboundWebhookSerializer(serializers.ModelSerializer):
    class Meta:
        model=OutboundWebhook
        fields="__all__"

class WebhookDeliverySerializer(serializers.ModelSerializer):
    webhook_name=serializers.CharField(source="webhook.name", read_only=True)
    class Meta:
        model=WebhookDelivery
        fields="__all__"
