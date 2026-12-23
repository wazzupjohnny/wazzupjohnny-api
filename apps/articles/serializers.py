from rest_framework import serializers

from .models import Article, ArticleSource


class ArticleSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ArticleSource
        fields = ["label", "url"]


class ArticlePreviewSerializer(serializers.ModelSerializer):
    publishedOn = serializers.DateField(source="published_on")
    readingMinutes = serializers.IntegerField(source="reading_minutes")

    class Meta:
        model = Article
        fields = ["slug", "title", "description", "publishedOn", "readingMinutes"]


class ArticleSerializer(ArticlePreviewSerializer):
    sources = ArticleSourceSerializer(many=True)

    class Meta(ArticlePreviewSerializer.Meta):
        fields = [*ArticlePreviewSerializer.Meta.fields, "body", "sources"]
