from django.db import models

class DeviceLocation(models.Model):
    device=models.OneToOneField("devices.Device", on_delete=models.CASCADE, related_name="location")
    latitude=models.FloatField()
    longitude=models.FloatField()
    label=models.CharField(max_length=120, blank=True)
    metadata=models.JSONField(default=dict, blank=True)
    updated_at=models.DateTimeField(auto_now=True)

class Geofence(models.Model):
    name=models.CharField(max_length=120)
    center_lat=models.FloatField()
    center_lng=models.FloatField()
    radius_meters=models.PositiveIntegerField(default=100)
    active=models.BooleanField(default=True)
