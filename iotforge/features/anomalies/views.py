"""Django REST API views for anomaly detection."""

# pyright: reportMissingImports=false, reportMissingModuleSource=false

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import Anomaly, AnomalySettings, AnomalyDetector, get_recent_sensor_data
from .serializers import AnomalySerializer, AnomalySettingsSerializer


class AnomalyViewSet(viewsets.ModelViewSet):
    """API endpoints for anomaly management."""

    queryset = Anomaly.objects.all()
    serializer_class = AnomalySerializer

    def get_queryset(self):
        """Filter anomalies based on query parameters."""
        queryset = Anomaly.objects.all()

        # Filter by device
        device_id = self.request.query_params.get('device_id')
        if device_id:
            queryset = queryset.filter(device_id=device_id)

        # Filter by severity
        severity = self.request.query_params.get('severity')
        if severity:
            queryset = queryset.filter(severity=severity)

        # Filter by resolved status
        resolved = self.request.query_params.get('resolved')
        if resolved is not None:
            queryset = queryset.filter(resolved=resolved.lower() == 'true')

        # Filter by time range
        hours = self.request.query_params.get('hours', 24)
        try:
            hours = int(hours)
            cutoff = timezone.now() - timedelta(hours=hours)
            queryset = queryset.filter(timestamp__gte=cutoff)
        except ValueError:
            pass

        return queryset.order_by('-timestamp')

    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        """Mark an anomaly as resolved."""
        anomaly = self.get_object()
        anomaly.resolved = True
        anomaly.resolved_at = timezone.now()
        anomaly.notes = request.data.get('notes', '')
        anomaly.save()

        serializer = self.get_serializer(anomaly)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def detect(self, request):
        """Run anomaly detection on specified device/field."""
        device_id = request.data.get('device_id')
        sensor_field = request.data.get('sensor_field')

        if not device_id or not sensor_field:
            return Response(
                {'error': 'device_id and sensor_field are required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Get recent data
        sensor_data = get_recent_sensor_data(device_id, sensor_field)

        # Run detection
        detector = AnomalyDetector()
        anomalies = detector.detect_anomalies(sensor_data)

        # Create anomaly records
        created_anomalies = []
        for anomaly_data in anomalies:
            if anomaly_data['sensor_field'] == sensor_field:
                anomaly = Anomaly.objects.create(**anomaly_data)
                created_anomalies.append(AnomalySerializer(anomaly).data)

        return Response({
            'detected_anomalies': len(created_anomalies),
            'anomalies': created_anomalies
        })

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get anomaly summary statistics."""
        hours = int(request.query_params.get('hours', 24))
        cutoff = timezone.now() - timedelta(hours=hours)

        # Count by severity
        severity_counts = Anomaly.objects.filter(
            timestamp__gte=cutoff
        ).values('severity').annotate(count=Count('severity'))

        # Count resolved vs unresolved
        resolution_counts = Anomaly.objects.filter(
            timestamp__gte=cutoff
        ).aggregate(
            total=Count('id'),
            resolved=Count('id', filter=Q(resolved=True)),
            unresolved=Count('id', filter=Q(resolved=False))
        )

        # Recent anomalies by device
        device_counts = Anomaly.objects.filter(
            timestamp__gte=cutoff
        ).values('device_id').annotate(count=Count('device_id'))[:10]

        return Response({
            'time_range_hours': hours,
            'severity_breakdown': list(severity_counts),
            'resolution_status': resolution_counts,
            'top_devices': list(device_counts)
        })


class AnomalySettingsViewSet(viewsets.ModelViewSet):
    """API endpoints for anomaly settings management."""

    queryset = AnomalySettings.objects.all()
    serializer_class = AnomalySettingsSerializer

    def get_queryset(self):
        """Return the single settings instance."""
        return AnomalySettings.objects.all()[:1]

    def get_object(self):
        """Get or create the settings instance."""
        settings_obj, created = AnomalySettings.objects.get_or_create(
            defaults={
                'enabled': True,
                'z_score_threshold': 3.0,
                'detection_window_hours': 24,
                'auto_resolve_hours': 168,
                'email_notifications': False,
                'notification_emails': []
            }
        )
        return settings_obj

    @action(detail=False, methods=['post'])
    def test_detection(self, request):
        """Test anomaly detection with sample data."""
        # Generate sample data with known anomalies
        import numpy as np
        from datetime import datetime

        sample_data = []
        base_time = datetime.now()

        # Normal data
        for i in range(80):
            sample_data.append({
                'device_id': 'test-device',
                'timestamp': base_time + timedelta(minutes=i*15),
                'temperature': np.random.normal(25.0, 2.0)
            })

        # Add anomalies
        for i in range(80, 100):
            # High anomaly
            if i == 85:
                temp = 45.0  # Way above normal
            # Low anomaly
            elif i == 95:
                temp = 5.0   # Way below normal
            else:
                temp = np.random.normal(25.0, 2.0)

            sample_data.append({
                'device_id': 'test-device',
                'timestamp': base_time + timedelta(minutes=i*15),
                'temperature': temp
            })

        # Run detection
        detector = AnomalyDetector()
        anomalies = detector.detect_anomalies(sample_data)

        return Response({
            'sample_size': len(sample_data),
            'detected_anomalies': len(anomalies),
            'anomalies': anomalies
        })
