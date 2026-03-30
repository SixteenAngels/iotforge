from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import DigitalTwinViewSet, TwinScenarioViewSet
router=DefaultRouter()
router.register("twins", DigitalTwinViewSet, basename="digital-twin")
router.register("scenarios", TwinScenarioViewSet, basename="twin-scenario")
urlpatterns=[path("", include(router.urls))]
