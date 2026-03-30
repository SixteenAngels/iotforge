from django.db import models

class ClassifierModel(models.Model):
    name=models.CharField(max_length=120)
    target_label=models.CharField(max_length=80)
    version=models.CharField(max_length=40, default="v1")
    status=models.CharField(max_length=40, default="draft")
    created_at=models.DateTimeField(auto_now_add=True)

class ClassifiedEvent(models.Model):
    model=models.ForeignKey(ClassifierModel, on_delete=models.CASCADE, related_name="events")
    label=models.CharField(max_length=80)
    confidence=models.FloatField(default=0.0)
    payload=models.JSONField(default=dict, blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering=["-created_at"]
