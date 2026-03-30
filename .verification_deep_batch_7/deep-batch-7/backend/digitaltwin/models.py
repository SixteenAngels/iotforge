from django.db import models

class DigitalTwin(models.Model):
    device=models.OneToOneField("devices.Device", on_delete=models.CASCADE, related_name="digital_twin")
    state=models.JSONField(default=dict, blank=True)
    simulation=models.JSONField(default=dict, blank=True)
    derived_metrics=models.JSONField(default=dict, blank=True)
    updated_at=models.DateTimeField(auto_now=True)

class TwinScenario(models.Model):
    twin=models.ForeignKey(DigitalTwin, on_delete=models.CASCADE, related_name="scenarios")
    name=models.CharField(max_length=120)
    input_state=models.JSONField(default=dict, blank=True)
    predicted_outcome=models.JSONField(default=dict, blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-created_at"]
