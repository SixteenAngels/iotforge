from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import OutboundWebhookViewSet, WebhookDeliveryViewSet
router=DefaultRouter()
router.register("hooks", OutboundWebhookViewSet, basename="webhook")
router.register("deliveries", WebhookDeliveryViewSet, basename="webhook-delivery")
urlpatterns=[path("", include(router.urls))]
