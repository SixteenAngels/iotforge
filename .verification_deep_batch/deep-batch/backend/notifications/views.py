from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import NotificationChannel, NotificationEvent
from .serializers import NotificationChannelSerializer, NotificationEventSerializer

class NotificationChannelViewSet(viewsets.ModelViewSet):
    queryset=NotificationChannel.objects.all()
    serializer_class=NotificationChannelSerializer

    @action(detail=True, methods=["post"])
    def test(self, request, pk=None):
        channel=self.get_object()
        event=NotificationEvent.objects.create(channel=channel, title="Test notification", severity="info", payload={"source":"iotforge"})
        return Response(NotificationEventSerializer(event).data, status=status.HTTP_201_CREATED)

class NotificationEventViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=NotificationEvent.objects.select_related("channel").all()
    serializer_class=NotificationEventSerializer
