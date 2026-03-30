from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import ScheduledJobViewSet
router=DefaultRouter()
router.register("jobs", ScheduledJobViewSet, basename="scheduled-job")
urlpatterns=[path("", include(router.urls))]
