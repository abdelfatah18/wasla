from django.urls import path
from drf_spectacular.views import SpectacularAPIView
from rest_framework.permissions import AllowAny

from .views import HealthView


class PublicSchemaView(SpectacularAPIView):
    authentication_classes: list = []
    permission_classes = [AllowAny]


urlpatterns = [
    path("health/", HealthView.as_view(), name="health"),
    path("schema/", PublicSchemaView.as_view(), name="schema"),
]
