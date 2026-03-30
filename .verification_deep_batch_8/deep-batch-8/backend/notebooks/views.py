from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Notebook, NotebookRun
from .serializers import NotebookSerializer, NotebookRunSerializer

class NotebookViewSet(viewsets.ModelViewSet):
    queryset=Notebook.objects.all()
    serializer_class=NotebookSerializer

    @action(detail=True, methods=["post"])
    def run(self, request, pk=None):
        notebook=self.get_object()
        run=NotebookRun.objects.create(notebook=notebook, status="completed", duration_seconds=12)
        return Response(NotebookRunSerializer(run).data, status=status.HTTP_201_CREATED)

class NotebookRunViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=NotebookRun.objects.select_related("notebook").all()
    serializer_class=NotebookRunSerializer
