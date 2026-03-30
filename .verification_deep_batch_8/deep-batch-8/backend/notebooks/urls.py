from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import NotebookViewSet, NotebookRunViewSet
router=DefaultRouter()
router.register("files", NotebookViewSet, basename="notebook")
router.register("runs", NotebookRunViewSet, basename="notebook-run")
urlpatterns=[path("", include(router.urls))]
