from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import AutomationRuleViewSet
router=DefaultRouter()
router.register("rules", AutomationRuleViewSet, basename="rule")
urlpatterns=[path("", include(router.urls))]
