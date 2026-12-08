from django.contrib import admin
from django.urls import path, include
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("api/token/", obtain_auth_token, name="api_token"),
    path("api/", include("inventory.api_urls")),
    path("", include("inventory.urls")),
]