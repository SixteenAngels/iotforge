from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import IncidentViewSet, RootCauseHintViewSet
router=DefaultRouter()
router.register("incidents", IncidentViewSet, basename="incident")
router.register("hints", RootCauseHintViewSet, basename="rootcause-hint")
urlpatterns=[path("", include(router.urls))]
