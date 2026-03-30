from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import MaintenancePlan, ServiceLog
from .serializers import MaintenancePlanSerializer, ServiceLogSerializer

class MaintenancePlanViewSet(viewsets.ModelViewSet):
    queryset=MaintenancePlan.objects.select_related("device").all()
    serializer_class=MaintenancePlanSerializer

    @action(detail=True, methods=["post"])
    def service(self, request, pk=None):
        plan=self.get_object()
        log=ServiceLog.objects.create(plan=plan, status="scheduled", notes=request.data.get("notes", ""))
        return Response(ServiceLogSerializer(log).data, status=status.HTTP_201_CREATED)

class ServiceLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=ServiceLog.objects.select_related("plan").all()
    serializer_class=ServiceLogSerializer
