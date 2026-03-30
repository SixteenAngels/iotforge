from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ForecastModelViewSet, ForecastPointViewSet
router=DefaultRouter()
router.register("models", ForecastModelViewSet, basename="forecast-model")
router.register("points", ForecastPointViewSet, basename="forecast-point")
urlpatterns=[path("", include(router.urls))]
