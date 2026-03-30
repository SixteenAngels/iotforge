from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import MaintenancePlanViewSet, ServiceLogViewSet
router=DefaultRouter()
router.register("plans", MaintenancePlanViewSet, basename="maintenance-plan")
router.register("logs", ServiceLogViewSet, basename="service-log")
urlpatterns=[path("", include(router.urls))]
