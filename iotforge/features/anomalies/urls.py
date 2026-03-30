"""URL routing for anomaly detection API."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create a router for the API endpoints
router = DefaultRouter()
router.register(r'anomalies', views.AnomalyViewSet)
router.register(r'settings', views.AnomalySettingsViewSet, basename='anomalysettings')

urlpatterns = [
    path('api/', include(router.urls)),
]