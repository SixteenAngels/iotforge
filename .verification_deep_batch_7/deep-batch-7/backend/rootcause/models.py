from django.db import models

class Incident(models.Model):
    title=models.CharField(max_length=160)
    severity=models.CharField(max_length=40, default="medium")
    status=models.CharField(max_length=40, default="open")
    summary=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

class RootCauseHint(models.Model):
    incident=models.ForeignKey(Incident, on_delete=models.CASCADE, related_name="hints")
    source=models.CharField(max_length=80, default="rule-engine")
    hypothesis=models.CharField(max_length=255)
    confidence=models.FloatField(default=0.0)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-confidence","-created_at"]
