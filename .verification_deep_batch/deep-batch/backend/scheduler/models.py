from django.db import models

class ScheduledJob(models.Model):
    TARGETS=[("device","Device"),("fleet","Fleet"),("backend","Backend Task")]
    name=models.CharField(max_length=120)
    cron=models.CharField(max_length=100, help_text="Cron expression, e.g. */15 * * * *")
    target_type=models.CharField(max_length=20, choices=TARGETS, default="device")
    target_ref=models.CharField(max_length=120, blank=True)
    command=models.CharField(max_length=100)
    payload=models.JSONField(default=dict, blank=True)
    enabled=models.BooleanField(default=True)
    last_run_at=models.DateTimeField(null=True, blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["name"]
