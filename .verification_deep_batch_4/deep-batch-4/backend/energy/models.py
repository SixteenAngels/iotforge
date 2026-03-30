from django.db import models

class EnergyProfile(models.Model):
    device=models.OneToOneField("devices.Device", on_delete=models.CASCADE, related_name="energy_profile")
    watts=models.FloatField(default=0)
    voltage=models.FloatField(default=0)
    current=models.FloatField(default=0)
    cost_per_kwh=models.FloatField(default=0.12)
    updated_at=models.DateTimeField(auto_now=True)

class EnergySnapshot(models.Model):
    device=models.ForeignKey("devices.Device", on_delete=models.CASCADE, related_name="energy_snapshots")
    watt_hours=models.FloatField(default=0)
    estimated_cost=models.FloatField(default=0)
    recorded_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-recorded_at"]
