from django.contrib import admin
from .models import NotificationChannel, NotificationEvent
admin.site.register(NotificationChannel)
admin.site.register(NotificationEvent)
