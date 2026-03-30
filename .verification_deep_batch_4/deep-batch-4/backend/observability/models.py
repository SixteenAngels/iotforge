from django.db import models

class MetricSample(models.Model):
    service=models.CharField(max_length=80)
    metric=models.CharField(max_length=80)
    value=models.FloatField()
    labels=models.JSONField(default=dict, blank=True)
    recorded_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-recorded_at"]
