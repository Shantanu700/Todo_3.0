from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from apps.core.api.v1.views import DropdownAV, LoginAV, TaskAV

# Write your urls here

urlpatterns = [
    path(
        "login/",
        LoginAV.as_view(),
    ),
    path(
        "api/token/",
        TokenObtainPairView.as_view(),
    ),
    path(
        "api/token/refresh/",
        TokenRefreshView.as_view(),
    ),
    path(
        "task/",
        TaskAV.as_view(),
    ),
]
