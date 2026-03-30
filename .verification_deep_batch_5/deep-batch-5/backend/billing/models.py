from django.db import models

class BillingPlan(models.Model):
    name=models.CharField(max_length=120)
    price_monthly=models.FloatField(default=0)
    device_limit=models.PositiveIntegerField(default=10)
    features=models.JSONField(default=list, blank=True)
    active=models.BooleanField(default=True)

class Invoice(models.Model):
    account_name=models.CharField(max_length=120)
    plan=models.ForeignKey(BillingPlan, on_delete=models.CASCADE, related_name="invoices")
    amount=models.FloatField(default=0)
    status=models.CharField(max_length=40, default="draft")
    issued_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-issued_at"]
