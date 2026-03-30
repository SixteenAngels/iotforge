from django.db import models


class Device(models.Model):
    device_id   = models.CharField(max_length=100, unique=True)
    name        = models.CharField(max_length=200)
    board       = models.CharField(max_length=50, default="esp32")
    fw_version  = models.CharField(max_length=20, blank=True, default="")
    is_online   = models.BooleanField(default=False)
    last_seen   = models.DateTimeField(null=True, blank=True)
    meta        = models.JSONField(default=dict, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.device_id})"


class SensorReading(models.Model):
    device      = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="readings")
    payload     = models.JSONField(default=dict)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-recorded_at"]
        indexes  = [models.Index(fields=["device", "-recorded_at"])]

    def __str__(self):
        return f"{self.device.device_id} @ {self.recorded_at}"


class Command(models.Model):
    PENDING  = "pending"
    SENT     = "sent"
    ACKED    = "acked"
    FAILED   = "failed"
    STATUS_CHOICES = [(s, s) for s in [PENDING, SENT, ACKED, FAILED]]

    device     = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="commands")
    cmd        = models.CharField(max_length=100)
    payload    = models.JSONField(default=dict)
    status     = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.device.device_id} → {self.cmd} ({self.status})"
