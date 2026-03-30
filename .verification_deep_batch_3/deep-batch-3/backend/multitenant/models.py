from django.db import models

class Tenant(models.Model):
    name=models.CharField(max_length=120, unique=True)
    slug=models.SlugField(unique=True)
    metadata=models.JSONField(default=dict, blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

class TenantMembership(models.Model):
    tenant=models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name="memberships")
    user=models.ForeignKey("auth.User", on_delete=models.CASCADE, related_name="tenant_memberships")
    role=models.CharField(max_length=40, default="member")
    created_at=models.DateTimeField(auto_now_add=True)
