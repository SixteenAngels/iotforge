from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/token/",         TokenObtainPairView.as_view()),
    path("api/auth/token/refresh/", TokenRefreshView.as_view()),
    path("api/", include("devices.urls")),
    path("api/forecasting/", include("forecasting.urls")),
    path("api/provisioning/", include("provisioning.urls")),
    path("api/secrets/", include("secretsmgr.urls")),
]
