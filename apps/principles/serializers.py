from rest_framework import serializers

from .models import Principle


class PrincipleSerializer(serializers.ModelSerializer):
    linkLabel = serializers.CharField(source="link_label")
    articleSlug = serializers.SerializerMethodField()
    externalUrl = serializers.URLField(source="external_url")

    class Meta:
        model = Principle
        fields = ["title", "text", "linkLabel", "articleSlug", "externalUrl"]

    def get_articleSlug(self, principle: Principle) -> str | None:
        article = principle.article
        return article.slug if article and article.is_published else None
