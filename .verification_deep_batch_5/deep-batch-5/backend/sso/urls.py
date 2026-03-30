from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import SSOProviderViewSet, SSOSessionViewSet
router=DefaultRouter()
router.register("providers", SSOProviderViewSet, basename="sso-provider")
router.register("sessions", SSOSessionViewSet, basename="sso-session")
urlpatterns=[path("", include(router.urls))]
