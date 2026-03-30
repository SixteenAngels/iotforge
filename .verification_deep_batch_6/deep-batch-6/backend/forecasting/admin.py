from django.contrib import admin
from .models import ForecastModel, ForecastPoint
admin.site.register(ForecastModel)
admin.site.register(ForecastPoint)
