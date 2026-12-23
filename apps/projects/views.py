from rest_framework.generics import ListAPIView

from apps.common.views import PublicCacheMixin

from .models import Project
from .serializers import ProjectSerializer


class ProjectListView(PublicCacheMixin, ListAPIView):
    queryset = Project.objects.published().prefetch_related("technologies")
    serializer_class = ProjectSerializer
