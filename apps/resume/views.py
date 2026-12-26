from django.http import FileResponse, Http404
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.views import PublicCacheMixin

from .models import Resume
from .serializers import ResumeSerializer

DOWNLOAD_NAME = "Евгений Покалюк - Frontend-разработчик.pdf"


class ResumeView(PublicCacheMixin, APIView):
    def get(self, request: Request) -> Response:
        resume = Resume.objects.published().first()
        data = ResumeSerializer(resume, context={"request": request}).data if resume else None
        return Response({"resume": data})


class ResumeDownloadView(PublicCacheMixin, APIView):
    """Постоянная ссылка: всегда отдаёт последнюю версию."""

    def get(self, _request: Request) -> FileResponse:
        resume = Resume.objects.published().first()
        if resume is None:
            raise Http404
        return FileResponse(resume.file.open(), as_attachment=True, filename=DOWNLOAD_NAME)
