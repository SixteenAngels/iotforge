from rest_framework import serializers
from .models import Notebook, NotebookRun

class NotebookSerializer(serializers.ModelSerializer):
    class Meta:
        model=Notebook
        fields="__all__"

class NotebookRunSerializer(serializers.ModelSerializer):
    notebook_name=serializers.CharField(source="notebook.name", read_only=True)
    class Meta:
        model=NotebookRun
        fields="__all__"
