from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import CameraFeed, CameraEvent
from .serializers import CameraFeedSerializer, CameraEventSerializer

class CameraFeedViewSet(viewsets.ModelViewSet):
    queryset=CameraFeed.objects.select_related("device").all()
    serializer_class=CameraFeedSerializer

    @action(detail=True, methods=["post"])
    def snapshot(self, request, pk=None):
        feed=self.get_object()
        event=CameraEvent.objects.create(feed=feed, event_type="snapshot", payload={"snapshot_url": feed.snapshot_url})
        return Response(CameraEventSerializer(event).data, status=status.HTTP_201_CREATED)

class CameraEventViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=CameraEvent.objects.select_related("feed").all()
    serializer_class=CameraEventSerializer
