from django.contrib import admin
from .models import DeviceLocation, Geofence
admin.site.register(DeviceLocation)
admin.site.register(Geofence)
