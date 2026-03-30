from django.db import models

class SecretReference(models.Model):
    name=models.CharField(max_length=120, unique=True)
    provider=models.CharField(max_length=80, default="vault")
    path=models.CharField(max_length=255)
    purpose=models.CharField(max_length=120, blank=True)
    rotation_days=models.PositiveIntegerField(default=90)
    active=models.BooleanField(default=True)

class SecretRotation(models.Model):
    secret=models.ForeignKey(SecretReference, on_delete=models.CASCADE, related_name="rotations")
    status=models.CharField(max_length=40, default="scheduled")
    rotated_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-rotated_at"]
