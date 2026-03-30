from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
import paho.mqtt.publish as publish
import json
from django.conf import settings

from .models import Device, SensorReading, Command
from .serializers import DeviceSerializer, SensorReadingSerializer, CommandSerializer


class DeviceViewSet(viewsets.ModelViewSet):
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer

    @action(detail=True, methods=["get"])
    def readings(self, request, pk=None):
        device = self.get_object()
        limit  = int(request.query_params.get("limit", 100))
        qs     = device.readings.all()[:limit]
        return Response(SensorReadingSerializer(qs, many=True).data)

    @action(detail=True, methods=["post"])
    def command(self, request, pk=None):
        """Send an MQTT command to the device."""
        device = self.get_object()
        cmd    = request.data.get("cmd")
        extra  = request.data.get("payload", {})
        if not cmd:
            return Response({"error": "cmd is required"}, status=400)

        record = Command.objects.create(device=device, cmd=cmd, payload=extra, status=Command.PENDING)

        try:
            payload = json.dumps({"cmd": cmd, "device_id": device.device_id, **extra})
            publish.single(
                topic=f"{device.device_id}/cmd",
                payload=payload,
                hostname=settings.MQTT_BROKER,
                port=settings.MQTT_PORT,
                auth={"username": settings.MQTT_USER, "password": settings.MQTT_PASS} if settings.MQTT_USER else None,
            )
            record.status = Command.SENT
            record.save()
        except Exception as e:
            record.status = Command.FAILED
            record.save()
            return Response({"error": str(e)}, status=500)

        return Response(CommandSerializer(record).data, status=201)

    @action(detail=True, methods=["post"])
    def ingest(self, request, pk=None):
        """HTTP ingestion endpoint (alternative to MQTT)."""
        device = self.get_object()
        device.last_seen = timezone.now()
        device.is_online = True
        device.save()
        reading = SensorReading.objects.create(device=device, payload=request.data)
        return Response(SensorReadingSerializer(reading).data, status=201)

    @action(detail=True, methods=["get"])
    def stats(self, request, pk=None):
        """Basic stats for a device."""
        device = self.get_object()
        count  = device.readings.count()
        latest = device.readings.first()
        return Response({
            "total_readings": count,
            "latest": SensorReadingSerializer(latest).data if latest else None,
            "is_online": device.is_online,
            "last_seen": device.last_seen,
        })
