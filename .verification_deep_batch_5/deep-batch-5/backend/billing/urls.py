from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import BillingPlanViewSet, InvoiceViewSet
router=DefaultRouter()
router.register("plans", BillingPlanViewSet, basename="billing-plan")
router.register("invoices", InvoiceViewSet, basename="invoice")
urlpatterns=[path("", include(router.urls))]
