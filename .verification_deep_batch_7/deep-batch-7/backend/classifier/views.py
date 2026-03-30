from rest_framework import viewsets
from .models import ClassifierModel, ClassifiedEvent
from .serializers import ClassifierModelSerializer, ClassifiedEventSerializer

class ClassifierModelViewSet(viewsets.ModelViewSet):
    queryset=ClassifierModel.objects.all()
    serializer_class=ClassifierModelSerializer

class ClassifiedEventViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=ClassifiedEvent.objects.select_related("model").all()
    serializer_class=ClassifiedEventSerializer
