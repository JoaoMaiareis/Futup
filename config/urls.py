from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # TODO back-end: API REST do contrato docs/api/api.md (ver core/urls.py).
    path("api/v1/", include("core.urls")),
    path("", include("web.urls")),
]
