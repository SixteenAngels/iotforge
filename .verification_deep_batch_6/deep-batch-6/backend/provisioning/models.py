from django.db import models

class ProvisioningProfile(models.Model):
    name=models.CharField(max_length=120)
    firmware_channel=models.CharField(max_length=80, default="stable")
    bootstrap_topic=models.CharField(max_length=120, default="devices/bootstrap")
    defaults=models.JSONField(default=dict, blank=True)
    active=models.BooleanField(default=True)

class ClaimCode(models.Model):
    profile=models.ForeignKey(ProvisioningProfile, on_delete=models.CASCADE, related_name="claim_codes")
    code=models.CharField(max_length=80, unique=True)
    claimed=models.BooleanField(default=False)
    claimed_by=models.CharField(max_length=120, blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-created_at"]
