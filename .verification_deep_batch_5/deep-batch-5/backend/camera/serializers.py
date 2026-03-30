from rest_framework import serializers
from .models import CameraFeed, CameraEvent

class CameraFeedSerializer(serializers.ModelSerializer):
    device_id=serializers.CharField(source="device.device_id", read_only=True)
    class Meta:
        model=CameraFeed
        fields="__all__"

class CameraEventSerializer(serializers.ModelSerializer):
    feed_name=serializers.CharField(source="feed.name", read_only=True)
    class Meta:
        model=CameraEvent
        fields="__all__"
