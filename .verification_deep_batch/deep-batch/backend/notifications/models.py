from django.db import models

class NotificationChannel(models.Model):
    TYPES=[("email","Email"),("slack","Slack"),("webhook","Webhook"),("sms","SMS")]
    name=models.CharField(max_length=120)
    channel_type=models.CharField(max_length=20, choices=TYPES, default="email")
    config=models.JSONField(default=dict, blank=True)
    enabled=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)

class NotificationEvent(models.Model):
    channel=models.ForeignKey("notifications.NotificationChannel", on_delete=models.CASCADE, related_name="events")
    title=models.CharField(max_length=160)
    severity=models.CharField(max_length=20, default="info")
    payload=models.JSONField(default=dict, blank=True)
    delivered=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-created_at"]
