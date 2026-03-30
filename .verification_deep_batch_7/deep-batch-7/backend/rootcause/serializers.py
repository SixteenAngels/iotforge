from rest_framework import serializers
from .models import Incident, RootCauseHint

class IncidentSerializer(serializers.ModelSerializer):
    class Meta:
        model=Incident
        fields="__all__"

class RootCauseHintSerializer(serializers.ModelSerializer):
    incident_title=serializers.CharField(source="incident.title", read_only=True)
    class Meta:
        model=RootCauseHint
        fields="__all__"
