from django.db import models

class MaintenancePlan(models.Model):
    name=models.CharField(max_length=120)
    device=models.ForeignKey("devices.Device", on_delete=models.CASCADE, related_name="maintenance_plans", null=True, blank=True)
    interval_days=models.PositiveIntegerField(default=30)
    checklist=models.JSONField(default=list, blank=True)
    active=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)

class ServiceLog(models.Model):
    plan=models.ForeignKey(MaintenancePlan, on_delete=models.CASCADE, related_name="service_logs")
    status=models.CharField(max_length=40, default="scheduled")
    notes=models.TextField(blank=True)
    completed_at=models.DateTimeField(null=True, blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-created_at"]
