from django.contrib import admin
from .models import OutboundWebhook, WebhookDelivery
admin.site.register(OutboundWebhook)
admin.site.register(WebhookDelivery)
