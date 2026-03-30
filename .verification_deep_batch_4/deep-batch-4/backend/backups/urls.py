from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import BackupJobViewSet
router=DefaultRouter()
router.register("jobs", BackupJobViewSet, basename="backup-job")
urlpatterns=[path("", include(router.urls))]
