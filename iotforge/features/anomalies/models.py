"""AI Anomaly Detection — Z-score based outlier detection."""

# pyright: reportMissingImports=false, reportMissingModuleSource=false

from pathlib import Path
from typing import List, Dict, Any
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from django.db import models
from django.conf import settings
from django.core.management.base import BaseCommand
from iotforge.constants import SENSORS


class AnomalyDetector:
    """Z-score based anomaly detection engine."""

    def __init__(self, threshold: float = 3.0, window_hours: int = 24):
        self.threshold = threshold
        self.window_hours = window_hours

    def detect_anomalies(self, sensor_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect anomalies in sensor data using Z-score method."""
        if len(sensor_data) < 10:  # Need minimum data points
            return []

        anomalies = []

        # Group by sensor field
        df = pd.DataFrame(sensor_data)
        if df.empty:
            return []

        # Process each numeric field
        for field in df.select_dtypes(include=[np.number]).columns:
            if field in ['id', 'device_id']:
                continue

            values = df[field].dropna()
            if len(values) < 10:
                continue

            # Calculate Z-scores
            mean = values.mean()
            std = values.std()

            if std == 0:  # No variation
                continue

            z_scores = np.abs((values - mean) / std)

            # Find anomalies
            anomaly_mask = z_scores > self.threshold
            anomaly_indices = values[anomaly_mask].index

            for idx in anomaly_indices:
                row = df.iloc[idx]
                anomalies.append({
                    'device_id': row.get('device_id', 'unknown'),
                    'sensor_field': field,
                    'value': float(row[field]),
                    'expected_mean': float(mean),
                    'expected_std': float(std),
                    'z_score': float(z_scores.iloc[idx - values.index[0]]),
                    'timestamp': row.get('timestamp', datetime.now()),
                    'severity': self._calculate_severity(float(z_scores.iloc[idx - values.index[0]]))
                })

        return anomalies

    def _calculate_severity(self, z_score: float) -> str:
        """Calculate anomaly severity based on Z-score."""
        if z_score >= 5.0:
            return 'critical'
        elif z_score >= 3.5:
            return 'high'
        elif z_score >= 2.5:
            return 'medium'
        else:
            return 'low'


class Anomaly(models.Model):
    """Anomaly detection results."""

    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    device_id = models.CharField(max_length=100)
    sensor_field = models.CharField(max_length=100)
    value = models.FloatField()
    expected_mean = models.FloatField()
    expected_std = models.FloatField()
    z_score = models.FloatField()
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    timestamp = models.DateTimeField()
    resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['device_id', 'timestamp']),
            models.Index(fields=['severity', 'resolved']),
        ]

    def __str__(self):
        return f"{self.device_id} - {self.sensor_field}: {self.z_score:.2f}Z ({self.severity})"

    @property
    def deviation_percentage(self):
        """Calculate percentage deviation from expected mean."""
        if self.expected_mean == 0:
            return 0
        return ((self.value - self.expected_mean) / self.expected_mean) * 100


class AnomalySettings(models.Model):
    """Global anomaly detection settings."""

    enabled = models.BooleanField(default=True)
    z_score_threshold = models.FloatField(default=3.0)
    detection_window_hours = models.IntegerField(default=24)
    auto_resolve_hours = models.IntegerField(default=168)  # 1 week
    email_notifications = models.BooleanField(default=False)
    notification_emails = models.JSONField(default=list, blank=True)

    class Meta:
        verbose_name = "Anomaly Settings"
        verbose_name_plural = "Anomaly Settings"


def get_recent_sensor_data(device_id: str, field: str, hours: int = 24) -> List[Dict[str, Any]]:
    """Get recent sensor data for anomaly detection."""
    from django.db import connection

    # This would typically query your sensor readings table
    # For now, return mock data
    cutoff = datetime.now() - timedelta(hours=hours)

    # Mock data - replace with actual sensor data query
    return [
        {
            'device_id': device_id,
            'timestamp': cutoff + timedelta(minutes=i*15),
            field: np.random.normal(25.0, 2.0)  # Normal temperature readings
        }
        for i in range(100)
    ]


class Command(BaseCommand):
    """Management command to run anomaly detection."""

    help = 'Run anomaly detection on recent sensor data'

    def add_arguments(self, parser):
        parser.add_argument('--device', help='Specific device ID to check')
        parser.add_argument('--dry-run', action='store_true', help='Show anomalies without saving')

    def handle(self, *args, **options):
        detector = AnomalyDetector()
        devices_to_check = []

        if options['device']:
            devices_to_check = [options['device']]
        else:
            # Get all active devices - replace with actual device query
            devices_to_check = ['esp32-01', 'esp8266-01', 'rpi-01']  # Mock devices

        total_anomalies = 0

        for device_id in devices_to_check:
            self.stdout.write(f"Checking device: {device_id}")

            # Check each sensor field
            for sensor_name, sensor_config in SENSORS.items():
                for field in sensor_config.get('fields', []):
                    sensor_data = get_recent_sensor_data(device_id, field)
                    anomalies = detector.detect_anomalies(sensor_data)

                    for anomaly_data in anomalies:
                        if options['dry_run']:
                            self.stdout.write(
                                f"  ANOMALY: {anomaly_data['sensor_field']} = {anomaly_data['value']:.2f} "
                                f"(Z={anomaly_data['z_score']:.2f}, {anomaly_data['severity']})"
                            )
                        else:
                            Anomaly.objects.create(**anomaly_data)
                            total_anomalies += 1

        if not options['dry_run']:
            self.stdout.write(self.style.SUCCESS(f"Created {total_anomalies} anomaly records"))
        else:
            self.stdout.write(f"Found {total_anomalies} potential anomalies (dry run)")
