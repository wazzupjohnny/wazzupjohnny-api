from collections.abc import Callable

from django.conf import settings
from django.http import HttpRequest, HttpResponse

ADMIN_URLCONF = "config.admin_urls"


class AdminHostMiddleware:
    """На хосте ADMIN_HOST отдаёт админку от корня, а API там недоступен."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        if settings.ADMIN_HOST and request.get_host() == settings.ADMIN_HOST:
            request.urlconf = ADMIN_URLCONF
        return self.get_response(request)
