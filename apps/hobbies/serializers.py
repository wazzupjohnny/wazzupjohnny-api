from rest_framework import serializers

from .models import Hobby


class HobbySerializer(serializers.ModelSerializer):
    imageUrl = serializers.ImageField(source="image")
    imageAlt = serializers.CharField(source="image_alt")
    linkLabel = serializers.CharField(source="link_label")
    linkUrl = serializers.URLField(source="link_url")

    class Meta:
        model = Hobby
        fields = ["title", "text", "imageUrl", "imageAlt", "linkLabel", "linkUrl"]
