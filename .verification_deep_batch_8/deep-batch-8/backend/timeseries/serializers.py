from rest_framework import serializers
from .models import TimeSeriesBucket, TimeSeriesPoint

class TimeSeriesBucketSerializer(serializers.ModelSerializer):
    class Meta:
        model=TimeSeriesBucket
        fields="__all__"

class TimeSeriesPointSerializer(serializers.ModelSerializer):
    bucket_name=serializers.CharField(source="bucket.name", read_only=True)
    class Meta:
        model=TimeSeriesPoint
        fields="__all__"
