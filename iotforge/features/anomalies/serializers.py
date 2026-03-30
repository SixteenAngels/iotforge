"""Django REST API serializers for anomaly detection."""

from rest_framework import serializers
from .models import Anomaly, AnomalySettings


class AnomalySerializer(serializers.ModelSerializer):
    """Serializer for Anomaly model."""

    deviation_percentage = serializers.ReadOnlyField()

    class Meta:
        model = Anomaly
        fields = [
            'id', 'device_id', 'sensor_field', 'value', 'expected_mean',
            'expected_std', 'z_score', 'severity', 'timestamp', 'resolved',
            'resolved_at', 'notes', 'deviation_percentage'
        ]
        read_only_fields = ['id', 'deviation_percentage']


class AnomalySettingsSerializer(serializers.ModelSerializer):
    """Serializer for AnomalySettings model."""

    class Meta:
        model = AnomalySettings
        fields = [
            'id', 'enabled', 'z_score_threshold', 'detection_window_hours',
            'auto_resolve_hours', 'email_notifications', 'notification_emails'
        ]
        read_only_fields = ['id']