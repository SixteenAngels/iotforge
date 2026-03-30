from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import CameraFeedViewSet, CameraEventViewSet
router=DefaultRouter()
router.register("feeds", CameraFeedViewSet, basename="camera-feed")
router.register("events", CameraEventViewSet, basename="camera-event")
urlpatterns=[path("", include(router.urls))]
