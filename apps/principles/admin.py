from django.contrib import admin

from apps.publishing.admin import RebuildsSiteMixin

from .models import Principle


@admin.register(Principle)
class PrincipleAdmin(RebuildsSiteMixin, admin.ModelAdmin):
    list_display = ["title", "article", "position", "is_published"]
    list_editable = ["position", "is_published"]
    list_select_related = ["article"]
    autocomplete_fields = ["article"]
