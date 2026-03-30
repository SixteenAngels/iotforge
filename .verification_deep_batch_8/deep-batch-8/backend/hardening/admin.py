from django.contrib import admin
from .models import SecurityPolicy, SecurityCheck
admin.site.register(SecurityPolicy)
admin.site.register(SecurityCheck)
