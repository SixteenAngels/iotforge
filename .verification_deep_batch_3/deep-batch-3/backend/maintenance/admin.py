from django.contrib import admin
from .models import MaintenancePlan, ServiceLog
admin.site.register(MaintenancePlan)
admin.site.register(ServiceLog)
