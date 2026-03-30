from django.contrib import admin
from .models import Device, SensorReading, Command
[admin.site.register(m) for m in [Device, SensorReading, Command]]
