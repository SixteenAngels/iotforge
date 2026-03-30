from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import SecurityPolicyViewSet, SecurityCheckViewSet
router=DefaultRouter()
router.register("policies", SecurityPolicyViewSet, basename="security-policy")
router.register("checks", SecurityCheckViewSet, basename="security-check")
urlpatterns=[path("", include(router.urls))]
