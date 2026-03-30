from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import ScheduledJob
from .serializers import ScheduledJobSerializer

class ScheduledJobViewSet(viewsets.ModelViewSet):
    queryset=ScheduledJob.objects.all()
    serializer_class=ScheduledJobSerializer

    @action(detail=True, methods=["post"])
    def run_now(self, request, pk=None):
        job=self.get_object()
        return Response({"id": job.id, "status": "queued", "command": job.command}, status=status.HTTP_202_ACCEPTED)
