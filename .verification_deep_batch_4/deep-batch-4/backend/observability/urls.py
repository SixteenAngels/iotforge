from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import MetricSampleViewSet
router=DefaultRouter()
router.register("metrics", MetricSampleViewSet, basename="metric-sample")
urlpatterns=[path("", include(router.urls))]
