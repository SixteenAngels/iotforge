from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import DeviceCredentialViewSet
router=DefaultRouter()
router.register("credentials", DeviceCredentialViewSet, basename="device-credential")
urlpatterns=[path("", include(router.urls))]
