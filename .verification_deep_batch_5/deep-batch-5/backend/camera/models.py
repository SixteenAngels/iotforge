from django.db import models

class CameraFeed(models.Model):
    name=models.CharField(max_length=120)
    device=models.ForeignKey("devices.Device", on_delete=models.CASCADE, related_name="camera_feeds", null=True, blank=True)
    stream_url=models.URLField()
    snapshot_url=models.URLField(blank=True)
    protocol=models.CharField(max_length=40, default="rtsp")
    active=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)

class CameraEvent(models.Model):
    feed=models.ForeignKey(CameraFeed, on_delete=models.CASCADE, related_name="events")
    event_type=models.CharField(max_length=80, default="snapshot")
    payload=models.JSONField(default=dict, blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-created_at"]
