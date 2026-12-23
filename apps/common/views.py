from django.conf import settings
from django.db import connection
from django.http import HttpRequest, JsonResponse
from django.utils.cache import patch_cache_control
from django.views.decorators.http import require_safe
from rest_framework.response import Response


@require_safe
def health(_request: HttpRequest) -> JsonResponse:
    """Проверка для Docker."""
    connection.ensure_connection()
    return JsonResponse({"status": "ok"})


class PublicCacheMixin:
    """Кеш для публичного API."""

    def finalize_response(self, *args, **kwargs) -> Response:
        response = super().finalize_response(*args, **kwargs)
        if response.status_code == 200:
            patch_cache_control(response, public=True, max_age=settings.API_CACHE_SECONDS)
        return response
