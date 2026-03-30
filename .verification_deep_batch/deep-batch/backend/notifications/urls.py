from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import NotificationChannelViewSet, NotificationEventViewSet
router=DefaultRouter()
router.register("channels", NotificationChannelViewSet, basename="notification-channel")
router.register("events", NotificationEventViewSet, basename="notification-event")
urlpatterns=[path("", include(router.urls))]
