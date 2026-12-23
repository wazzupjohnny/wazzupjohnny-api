from django.contrib import admin
from django.db import models
from django.forms import Textarea

from apps.publishing.admin import RebuildsSiteMixin

from .models import Article, ArticleSource


class ArticleSourceInline(admin.TabularInline):
    model = ArticleSource
    extra = 1


@admin.register(Article)
class ArticleAdmin(RebuildsSiteMixin, admin.ModelAdmin):
    list_display = ["title", "published_on", "is_published"]
    list_editable = ["is_published"]
    list_filter = ["is_published", "published_on"]
    search_fields = ["title", "description", "body"]
    prepopulated_fields = {"slug": ["title"]}
    inlines = [ArticleSourceInline]
    formfield_overrides = {
        models.TextField: {"widget": Textarea(attrs={"rows": 32, "class": "vLargeTextField"})},
    }

    def get_readonly_fields(self, request, obj=None):
        """Адрес созданной статьи не меняется: на него уже ведут ссылки и поисковики."""
        return ["slug"] if obj else []

    def get_prepopulated_fields(self, request, obj=None):
        return {} if obj else self.prepopulated_fields
