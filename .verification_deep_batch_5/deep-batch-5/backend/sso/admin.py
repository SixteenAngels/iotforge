from django.contrib import admin
from .models import SSOProvider, SSOSession
admin.site.register(SSOProvider)
admin.site.register(SSOSession)
