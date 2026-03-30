from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ClassifierModelViewSet, ClassifiedEventViewSet
router=DefaultRouter()
router.register("models", ClassifierModelViewSet, basename="classifier-model")
router.register("events", ClassifiedEventViewSet, basename="classified-event")
urlpatterns=[path("", include(router.urls))]
