from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import TimeSeriesBucketViewSet, TimeSeriesPointViewSet
router=DefaultRouter()
router.register("buckets", TimeSeriesBucketViewSet, basename="timeseries-bucket")
router.register("points", TimeSeriesPointViewSet, basename="timeseries-point")
urlpatterns=[path("", include(router.urls))]
