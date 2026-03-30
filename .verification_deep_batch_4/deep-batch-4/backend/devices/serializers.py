from rest_framework import serializers
from .models import Device, SensorReading, Command


class SensorReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model  = SensorReading
        fields = ["id", "payload", "recorded_at"]


class CommandSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Command
        fields = ["id", "cmd", "payload", "status", "created_at"]


class DeviceSerializer(serializers.ModelSerializer):
    readings_count = serializers.IntegerField(source="readings.count", read_only=True)
    latest_reading = serializers.SerializerMethodField()

    class Meta:
        model  = Device
        fields = ["id", "device_id", "name", "board", "fw_version",
                  "is_online", "last_seen", "meta", "created_at", "readings_count", "latest_reading"]

    def get_latest_reading(self, obj):
        r = obj.readings.first()
        return SensorReadingSerializer(r).data if r else None
