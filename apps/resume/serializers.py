from django.utils.timezone import localdate
from rest_framework import serializers
from rest_framework.reverse import reverse

from .models import Resume


class ResumeSerializer(serializers.ModelSerializer):
    downloadUrl = serializers.SerializerMethodField()
    sizeBytes = serializers.IntegerField(source="file.size")
    updatedOn = serializers.SerializerMethodField()

    class Meta:
        model = Resume
        fields = ["downloadUrl", "sizeBytes", "updatedOn"]

    def get_downloadUrl(self, _resume: Resume) -> str:
        return reverse("resume-download", request=self.context["request"])

    def get_updatedOn(self, resume: Resume) -> str:
        """Дата по местному времени, иначе ночью она съедет на день."""
        return localdate(resume.updated_at).isoformat()
