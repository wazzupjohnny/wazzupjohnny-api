from django.contrib import admin

from apps.publishing.admin import RebuildsSiteMixin

from .models import Project, Technology


@admin.register(Technology)
class TechnologyAdmin(RebuildsSiteMixin, admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Project)
class ProjectAdmin(RebuildsSiteMixin, admin.ModelAdmin):
    list_display = ["title", "year", "position", "is_featured", "is_published"]
    list_editable = ["position", "is_published"]
    list_filter = ["is_published", "is_featured", "year", "technologies"]
    search_fields = ["title", "description"]
    prepopulated_fields = {"slug": ["title"]}
    autocomplete_fields = ["technologies"]
    fieldsets = [
        (None, {"fields": ["title", "slug", "description", "year", "technologies"]}),
        ("Ссылки и обложка", {"fields": ["live_url", "source_url", "cover"]}),
        ("Показ на сайте", {"fields": ["is_published", "is_featured", "position"]}),
    ]
