from django.contrib import admin
from .models import SecretReference, SecretRotation
admin.site.register(SecretReference)
admin.site.register(SecretRotation)
