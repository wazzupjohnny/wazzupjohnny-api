from rest_framework.generics import ListAPIView

from apps.common.views import PublicCacheMixin

from .models import Principle
from .serializers import PrincipleSerializer


class PrincipleListView(PublicCacheMixin, ListAPIView):
    queryset = Principle.objects.published().select_related("article")
    serializer_class = PrincipleSerializer
