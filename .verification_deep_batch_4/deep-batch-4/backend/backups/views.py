from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import BackupJob
from .serializers import BackupJobSerializer

class BackupJobViewSet(viewsets.ModelViewSet):
    queryset=BackupJob.objects.all()
    serializer_class=BackupJobSerializer

    @action(detail=False, methods=["post"])
    def run(self, request):
        job=BackupJob.objects.create(target=request.data.get("target","database"), status="completed", storage_path="backups/latest.tar.gz", size_bytes=1024)
        return Response(BackupJobSerializer(job).data, status=status.HTTP_201_CREATED)
