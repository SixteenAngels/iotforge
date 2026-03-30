from django.db import models

class AutomationRule(models.Model):
    COMPARATORS=[("gt",">"),("gte",">="),("lt","<"),("lte","<="),("eq","==")]
    ACTIONS=[("mqtt","MQTT Command"),("shadow","Shadow Update"),("webhook","Webhook")]
    name=models.CharField(max_length=120)
    device=models.ForeignKey("devices.Device", on_delete=models.CASCADE, related_name="automation_rules", null=True, blank=True)
    field=models.CharField(max_length=100)
    comparator=models.CharField(max_length=10, choices=COMPARATORS, default="gt")
    threshold=models.FloatField()
    action_type=models.CharField(max_length=20, choices=ACTIONS, default="mqtt")
    action_payload=models.JSONField(default=dict, blank=True)
    enabled=models.BooleanField(default=True)
    last_triggered_at=models.DateTimeField(null=True, blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["name"]
