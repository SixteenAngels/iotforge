from django.db import models

class AuditLog(models.Model):
    actor=models.CharField(max_length=120)
    action=models.CharField(max_length=120)
    resource=models.CharField(max_length=120)
    status=models.CharField(max_length=40, default="success")
    ip_address=models.GenericIPAddressField(null=True, blank=True)
    metadata=models.JSONField(default=dict, blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-created_at"]
