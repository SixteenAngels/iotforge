from rest_framework import serializers
from .models import BillingPlan, Invoice

class BillingPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model=BillingPlan
        fields="__all__"

class InvoiceSerializer(serializers.ModelSerializer):
    plan_name=serializers.CharField(source="plan.name", read_only=True)
    class Meta:
        model=Invoice
        fields="__all__"
