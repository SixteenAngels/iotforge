from rest_framework import filters, viewsets
from .models import AuditLog
from .serializers import AuditLogSerializer

class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=AuditLog.objects.all()
    serializer_class=AuditLogSerializer
    filter_backends=[filters.SearchFilter]
    search_fields=["actor","action","resource","status"]
