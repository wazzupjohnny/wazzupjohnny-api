from django.contrib import admin, messages
from django.db import transaction
from django.http import HttpRequest

from .github import is_rebuild_configured, request_site_rebuild


class RebuildsSiteMixin(admin.ModelAdmin):
    """Пересобирает сайт один раз после любого изменения через админку.

    Все изменяющие запросы админки проходят через `log_*`, поэтому достаточно
    отметить запрос там, а отправку отложить до фиксации транзакции.
    """

    _scheduled_attribute = "_site_rebuild_scheduled"

    def log_addition(self, request, obj, message):
        self._schedule_rebuild(request)
        return super().log_addition(request, obj, message)

    def log_change(self, request, obj, message):
        self._schedule_rebuild(request)
        return super().log_change(request, obj, message)

    def log_deletions(self, request, queryset):
        self._schedule_rebuild(request)
        return super().log_deletions(request, queryset)

    def _schedule_rebuild(self, request: HttpRequest) -> None:
        if not is_rebuild_configured() or getattr(request, self._scheduled_attribute, False):
            return
        setattr(request, self._scheduled_attribute, True)
        transaction.on_commit(lambda: self._rebuild(request))

    def _rebuild(self, request: HttpRequest) -> None:
        if request_site_rebuild():
            self.message_user(request, "Сайт обновится через пару минут.", messages.INFO)
        else:
            self.message_user(
                request,
                "Изменения сохранены, но пересборка сайта не запустилась.",
                messages.WARNING,
            )
