from rest_framework import serializers

from .models import Project


class ProjectSerializer(serializers.ModelSerializer):
    liveUrl = serializers.URLField(source="live_url")
    sourceUrl = serializers.URLField(source="source_url")
    coverUrl = serializers.ImageField(source="cover")
    isFeatured = serializers.BooleanField(source="is_featured")
    technologies = serializers.SlugRelatedField(slug_field="name", many=True, read_only=True)

    class Meta:
        model = Project
        fields = [
            "slug",
            "title",
            "description",
            "year",
            "liveUrl",
            "sourceUrl",
            "coverUrl",
            "isFeatured",
            "technologies",
        ]
        read_only_fields = fields
