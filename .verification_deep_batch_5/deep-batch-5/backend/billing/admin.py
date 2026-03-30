from django.contrib import admin
from .models import BillingPlan, Invoice
admin.site.register(BillingPlan)
admin.site.register(Invoice)
