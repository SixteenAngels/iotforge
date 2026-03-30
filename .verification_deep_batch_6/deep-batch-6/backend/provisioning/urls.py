from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ProvisioningProfileViewSet, ClaimCodeViewSet
router=DefaultRouter()
router.register("profiles", ProvisioningProfileViewSet, basename="provisioning-profile")
router.register("claims", ClaimCodeViewSet, basename="claim-code")
urlpatterns=[path("", include(router.urls))]
