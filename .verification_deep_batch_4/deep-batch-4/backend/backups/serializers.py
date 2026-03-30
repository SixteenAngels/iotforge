from rest_framework import serializers
from .models import BackupJob

class BackupJobSerializer(serializers.ModelSerializer):
    class Meta:
        model=BackupJob
        fields="__all__"
