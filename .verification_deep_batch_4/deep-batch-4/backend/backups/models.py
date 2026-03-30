from django.db import models

class BackupJob(models.Model):
    target=models.CharField(max_length=80, default="database")
    status=models.CharField(max_length=40, default="pending")
    storage_path=models.CharField(max_length=255, blank=True)
    size_bytes=models.BigIntegerField(default=0)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-created_at"]
