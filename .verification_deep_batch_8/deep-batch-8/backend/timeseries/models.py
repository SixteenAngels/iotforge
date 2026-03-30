from django.db import models

class TimeSeriesBucket(models.Model):
    name=models.CharField(max_length=120)
    retention_days=models.PositiveIntegerField(default=30)
    downsample_minutes=models.PositiveIntegerField(default=15)
    active=models.BooleanField(default=True)

class TimeSeriesPoint(models.Model):
    bucket=models.ForeignKey(TimeSeriesBucket, on_delete=models.CASCADE, related_name="points")
    series=models.CharField(max_length=120)
    value=models.FloatField()
    labels=models.JSONField(default=dict, blank=True)
    recorded_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-recorded_at"]
