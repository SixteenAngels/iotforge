from rest_framework import viewsets
from .models import BillingPlan, Invoice
from .serializers import BillingPlanSerializer, InvoiceSerializer

class BillingPlanViewSet(viewsets.ModelViewSet):
    queryset=BillingPlan.objects.all()
    serializer_class=BillingPlanSerializer

class InvoiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset=Invoice.objects.select_related("plan").all()
    serializer_class=InvoiceSerializer
