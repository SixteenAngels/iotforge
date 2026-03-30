from django.db import models

class OutboundWebhook(models.Model):
    name=models.CharField(max_length=120)
    event=models.CharField(max_length=80)
    target_url=models.URLField()
    secret=models.CharField(max_length=120, blank=True)
    enabled=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)

class WebhookDelivery(models.Model):
    webhook=models.ForeignKey(OutboundWebhook, on_delete=models.CASCADE, related_name="deliveries")
    status_code=models.PositiveIntegerField(default=202)
    payload=models.JSONField(default=dict, blank=True)
    delivered_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-delivered_at"]
