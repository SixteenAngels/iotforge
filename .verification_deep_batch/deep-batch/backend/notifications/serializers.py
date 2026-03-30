from rest_framework import serializers
from .models import NotificationChannel, NotificationEvent

class NotificationChannelSerializer(serializers.ModelSerializer):
    class Meta:
        model=NotificationChannel
        fields="__all__"

class NotificationEventSerializer(serializers.ModelSerializer):
    channel_name=serializers.CharField(source="channel.name", read_only=True)
    class Meta:
        model=NotificationEvent
        fields="__all__"
