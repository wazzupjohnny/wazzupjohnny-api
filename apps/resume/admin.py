from django.contrib import admin
from django.http import HttpRequest

from apps.publishing.admin import RebuildsSiteMixin

from .models import Resume


@admin.register(Resume)
class ResumeAdmin(RebuildsSiteMixin, admin.ModelAdmin):
    list_display = ["__str__", "updated_at", "is_published"]
    fields = ["file", "is_published"]

    def has_add_permission(self, request: HttpRequest) -> bool:
        return super().has_add_permission(request) and not Resume.objects.exists()

    def has_delete_permission(self, request: HttpRequest, obj: Resume | None = None) -> bool:
        """Чтобы убрать резюме с сайта, достаточно снять галочку."""
        return False
