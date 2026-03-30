from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import SecretReferenceViewSet, SecretRotationViewSet
router=DefaultRouter()
router.register("references", SecretReferenceViewSet, basename="secret-reference")
router.register("rotations", SecretRotationViewSet, basename="secret-rotation")
urlpatterns=[path("", include(router.urls))]
