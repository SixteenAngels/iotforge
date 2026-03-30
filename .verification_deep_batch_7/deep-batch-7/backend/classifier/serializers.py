from rest_framework import serializers
from .models import ClassifierModel, ClassifiedEvent

class ClassifierModelSerializer(serializers.ModelSerializer):
    class Meta:
        model=ClassifierModel
        fields="__all__"

class ClassifiedEventSerializer(serializers.ModelSerializer):
    model_name=serializers.CharField(source="model.name", read_only=True)
    class Meta:
        model=ClassifiedEvent
        fields="__all__"
