from django import forms
from django.contrib import admin
from django.core.files.base import File
from django.core.files.uploadedfile import UploadedFile

from apps.publishing.admin import RebuildsSiteMixin

from .images import prepare_photo
from .models import Hobby


class HobbyForm(forms.ModelForm):
    def clean_image(self) -> File:
        image = self.cleaned_data["image"]
        return prepare_photo(image) if isinstance(image, UploadedFile) else image


@admin.register(Hobby)
class HobbyAdmin(RebuildsSiteMixin, admin.ModelAdmin):
    form = HobbyForm
    list_display = ["title", "position", "is_published"]
    list_editable = ["position", "is_published"]
    fieldsets = [
        (None, {"fields": ["title", "text", "image", "image_alt"]}),
        ("Ссылка", {"fields": ["link_label", "link_url"]}),
        ("Показ на сайте", {"fields": ["is_published", "position"]}),
    ]
