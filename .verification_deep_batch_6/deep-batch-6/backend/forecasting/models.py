from django.db import models

class ForecastModel(models.Model):
    name=models.CharField(max_length=120)
    device=models.ForeignKey("devices.Device", on_delete=models.CASCADE, related_name="forecast_models", null=True, blank=True)
    field=models.CharField(max_length=80)
    horizon_hours=models.PositiveIntegerField(default=24)
    status=models.CharField(max_length=40, default="draft")
    created_at=models.DateTimeField(auto_now_add=True)

class ForecastPoint(models.Model):
    model=models.ForeignKey(ForecastModel, on_delete=models.CASCADE, related_name="points")
    timestamp=models.DateTimeField()
    predicted_value=models.FloatField()
    confidence=models.FloatField(default=0.8)

    class Meta:
        ordering=["timestamp"]
