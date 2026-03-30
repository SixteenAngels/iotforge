from django.db import models

class DeviceCredential(models.Model):
    device=models.OneToOneField("devices.Device", on_delete=models.CASCADE, related_name="credential")
    auth_type=models.CharField(max_length=40, default="certificate")
    token=models.CharField(max_length=255, blank=True)
    certificate_fingerprint=models.CharField(max_length=255, blank=True)
    rotation_due_at=models.DateTimeField(null=True, blank=True)
    active=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)
