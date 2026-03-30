from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import AutomationRule
from .serializers import AutomationRuleSerializer

class AutomationRuleViewSet(viewsets.ModelViewSet):
    queryset=AutomationRule.objects.select_related("device").all()
    serializer_class=AutomationRuleSerializer

    @action(detail=True, methods=["post"])
    def toggle(self, request, pk=None):
        rule=self.get_object()
        rule.enabled=not rule.enabled
        rule.save(update_fields=["enabled"])
        return Response({"id": rule.id, "enabled": rule.enabled}, status=status.HTTP_200_OK)
