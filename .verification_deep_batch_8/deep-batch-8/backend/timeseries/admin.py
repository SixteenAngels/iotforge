from django.contrib import admin
from .models import TimeSeriesBucket, TimeSeriesPoint
admin.site.register(TimeSeriesBucket)
admin.site.register(TimeSeriesPoint)
