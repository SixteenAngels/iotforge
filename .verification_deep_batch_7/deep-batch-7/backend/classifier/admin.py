from django.contrib import admin
from .models import ClassifierModel, ClassifiedEvent
admin.site.register(ClassifierModel)
admin.site.register(ClassifiedEvent)
