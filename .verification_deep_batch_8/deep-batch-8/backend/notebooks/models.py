from django.db import models

class Notebook(models.Model):
    name=models.CharField(max_length=120)
    kernel=models.CharField(max_length=80, default="python3")
    owner=models.CharField(max_length=120, blank=True)
    path=models.CharField(max_length=255)
    shared=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)

class NotebookRun(models.Model):
    notebook=models.ForeignKey(Notebook, on_delete=models.CASCADE, related_name="runs")
    status=models.CharField(max_length=40, default="queued")
    duration_seconds=models.PositiveIntegerField(default=0)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-created_at"]
