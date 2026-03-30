"""Django app configuration for anomalies feature."""

from django.apps import AppConfig


class AnomaliesConfig(AppConfig):
    """Configuration for the anomalies Django app."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'iotforge.features.anomalies'
    verbose_name = 'AI Anomaly Detection'