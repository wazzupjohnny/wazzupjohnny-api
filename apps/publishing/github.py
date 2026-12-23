"""Пересборка сайта через GitHub Actions."""

import json
import logging
from urllib.error import URLError
from urllib.request import Request, urlopen

from django.conf import settings

logger = logging.getLogger(__name__)

DISPATCH_URL = "https://api.github.com/repos/{repository}/dispatches"
CONTENT_UPDATED_EVENT = "content-updated"
TIMEOUT_SECONDS = 5


def is_rebuild_configured() -> bool:
    return bool(settings.GITHUB_DISPATCH_TOKEN and settings.GITHUB_WEB_REPOSITORY)


def request_site_rebuild() -> bool:
    """True, если GitHub принял запрос."""
    request = Request(  # noqa: S310
        DISPATCH_URL.format(repository=settings.GITHUB_WEB_REPOSITORY),
        data=json.dumps({"event_type": CONTENT_UPDATED_EVENT}).encode(),
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {settings.GITHUB_DISPATCH_TOKEN}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS):  # noqa: S310
            return True
    except (URLError, TimeoutError):
        logger.exception("Не удалось запустить пересборку сайта")
        return False
