from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import DeviceLocationViewSet, GeofenceViewSet
router=DefaultRouter()
router.register("locations", DeviceLocationViewSet, basename="location")
router.register("geofences", GeofenceViewSet, basename="geofence")
urlpatterns=[path("", include(router.urls))]
