from django.db import models

class SecurityPolicy(models.Model):
    name=models.CharField(max_length=120)
    control=models.CharField(max_length=120)
    status=models.CharField(max_length=40, default="planned")
    details=models.JSONField(default=dict, blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

class SecurityCheck(models.Model):
    policy=models.ForeignKey(SecurityPolicy, on_delete=models.CASCADE, related_name="checks")
    check_name=models.CharField(max_length=120)
    passed=models.BooleanField(default=False)
    notes=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-created_at"]
