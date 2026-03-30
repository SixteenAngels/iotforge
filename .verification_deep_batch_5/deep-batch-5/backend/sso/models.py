from django.db import models

class SSOProvider(models.Model):
    name=models.CharField(max_length=120)
    provider_type=models.CharField(max_length=40, default="oidc")
    issuer=models.URLField(blank=True)
    client_id=models.CharField(max_length=255)
    scopes=models.JSONField(default=list, blank=True)
    enabled=models.BooleanField(default=True)

class SSOSession(models.Model):
    provider=models.ForeignKey(SSOProvider, on_delete=models.CASCADE, related_name="sessions")
    subject=models.CharField(max_length=255)
    email=models.EmailField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-created_at"]
