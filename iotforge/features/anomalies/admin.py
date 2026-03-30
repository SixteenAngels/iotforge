"""Django admin configuration for anomaly detection."""

# pyright: reportMissingImports=false, reportMissingModuleSource=false

from django.contrib import admin
from .models import Anomaly, AnomalySettings


@admin.register(Anomaly)
class AnomalyAdmin(admin.ModelAdmin):
    """Admin interface for Anomaly model."""

    list_display = [
        'device_id', 'sensor_field', 'value', 'z_score', 'severity',
        'timestamp', 'resolved', 'resolved_at'
    ]
    list_filter = ['severity', 'resolved', 'timestamp', 'sensor_field']
    search_fields = ['device_id', 'sensor_field', 'notes']
    readonly_fields = ['deviation_percentage']
    ordering = ['-timestamp']

    fieldsets = (
        ('Anomaly Details', {
            'fields': ('device_id', 'sensor_field', 'value', 'expected_mean', 'expected_std')
        }),
        ('Detection Results', {
            'fields': ('z_score', 'severity', 'deviation_percentage')
        }),
        ('Status', {
            'fields': ('resolved', 'resolved_at', 'notes')
        }),
        ('Timestamps', {
            'fields': ('timestamp',),
            'classes': ('collapse',)
        }),
    )


@admin.register(AnomalySettings)
class AnomalySettingsAdmin(admin.ModelAdmin):
    """Admin interface for AnomalySettings model."""

    list_display = ['enabled', 'z_score_threshold', 'detection_window_hours', 'email_notifications']
    fieldsets = (
        ('Detection Settings', {
            'fields': ('enabled', 'z_score_threshold', 'detection_window_hours')
        }),
        ('Resolution Settings', {
            'fields': ('auto_resolve_hours',)
        }),
        ('Notifications', {
            'fields': ('email_notifications', 'notification_emails')
        }),
    )

    def has_add_permission(self, request):
        """Only allow one settings instance."""
        return not AnomalySettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of settings."""
        return False
