from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import EnergyProfileViewSet, EnergySnapshotViewSet
router=DefaultRouter()
router.register("profiles", EnergyProfileViewSet, basename="energy-profile")
router.register("snapshots", EnergySnapshotViewSet, basename="energy-snapshot")
urlpatterns=[path("", include(router.urls))]
