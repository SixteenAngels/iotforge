from django.contrib import admin
from .models import EnergyProfile, EnergySnapshot
admin.site.register(EnergyProfile)
admin.site.register(EnergySnapshot)
